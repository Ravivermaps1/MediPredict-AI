
from pathlib import Path
from report_analyzer.medical_validator import validate_parameter
from fastapi import FastAPI, UploadFile, File, HTTPException
from report_analyzer.extract_text import extract_document
from report_analyzer.parameter_extractor import extract_parameters
from report_analyzer.interpretation_engine import interpret_report
from report_analyzer.rag_interpreter import generate_rag_explanation
from report_analyzer.ai_response_validator import validate_ai_response

from report_analyzer.database import (
    get_db_connection,
    save_report_parameters,
    update_report_status
)

app = FastAPI(
    title="MediPredict AI",
    description="Intelligent Healthcare Analysis Platform",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = BASE_DIR / "data" / "raw" / "uploads"

ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}

MAX_FILE_SIZE = 15 * 1024 * 1024


@app.get("/")
def home():
    return {
        "message": "Welcome to MediPredict AI",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "MediPredict AI"
    }



@app.post("/upload-report")
async def upload_report(file: UploadFile = File(...)):
    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, JPG, JPEG and PNG files are allowed."
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 15 MB."
        )

    # Basic file signature validation
    if extension == ".pdf" and not content.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="Invalid PDF file.")

    if extension in {".jpg", ".jpeg"} and not content.startswith(b"\xff\xd8\xff"):
        raise HTTPException(status_code=400, detail="Invalid JPEG file.")

    if extension == ".png" and not content.startswith(b"\x89PNG\r\n\x1a\n"):
        raise HTTPException(status_code=400, detail="Invalid PNG file.")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    safe_filename = Path(file.filename).name
    file_path = UPLOAD_DIR / safe_filename

    if file_path.exists():
        raise HTTPException(
            status_code=409,
            detail="A file with this name already exists."
        )

    # Save the uploaded file
    file_path.write_bytes(content)

    connection = None

    try:
        # Save upload details in PostgreSQL
        connection = get_db_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO reports (filename, file_type, processing_status)
                VALUES (%s, %s, %s)
                RETURNING id;
                """,
                (safe_filename, extension.lstrip("."), "uploaded")
            )

            report_id = cursor.fetchone()[0]

        connection.commit()

    except Exception as error:
        # Remove saved file if database insertion fails
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Database error while saving report record."
        ) from error

    finally:
        if connection is not None:
            connection.close()

    return {
        "message": "Medical report uploaded successfully.",
        "report_id": report_id,
        "filename": safe_filename,
        "file_size_bytes": len(content),
        "status": "uploaded"
    }

@app.post("/process-report/{filename}")
async def process_report(filename: str):

    file_path = UPLOAD_DIR / Path(filename).name

    if not file_path.exists() or file_path.name != filename:
        raise HTTPException(
            status_code=404,
            detail="Uploaded report not found."
        )

    try:
        result = extract_document(str(file_path))

        return {
            "message": "Report text extraction completed.",
            "filename": filename,
            "extraction_result": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Report processing failed: {str(error)}"
        )


@app.post("/extract-parameters/{filename}")
async def extract_report_parameters(filename: str):

    file_path = UPLOAD_DIR / Path(filename).name

    if not file_path.exists() or file_path.name != filename:
        raise HTTPException(
            status_code=404,
            detail="Uploaded report not found."
        )

    try:
        extraction_result = extract_document(str(file_path))

        full_text = extraction_result.get("full_text", "")

        if not full_text:
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted from the report."
            )

        parameters = extract_parameters(full_text)

        # Find the report ID in PostgreSQL.
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id
                    FROM reports
                    WHERE filename = %s
                    ORDER BY id DESC
                    LIMIT 1
                    """,
                    (filename,)
                )

                report_record = cursor.fetchone()

            if not report_record:
                raise HTTPException(
                    status_code=404,
                    detail="Report record not found in database."
                )

            report_id = report_record[0]

        finally:
            connection.close()

        # Save extracted parameters in PostgreSQL.
        saved_count = save_report_parameters(
            report_id,
            parameters
        )

        update_report_status(
            report_id,
            "extracted"
        )
        return {
            "message": "Parameter extraction and database saving completed.",
            "filename": filename,
            "report_id": report_id,
            "total_parameters": len(parameters),
            "saved_parameters": saved_count,
            "parameters": parameters
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Parameter extraction failed: {str(error)}"
        )


@app.post("/validate-report/{filename}")
async def validate_report(filename: str):

    file_path = UPLOAD_DIR / Path(filename).name

    if not file_path.exists() or file_path.name != filename:
        raise HTTPException(
            status_code=404,
            detail="Uploaded report not found."
        )

    try:
        extraction_result = extract_document(str(file_path))
        full_text = extraction_result.get("full_text", "")

        if not full_text:
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted."
            )

        parameters = extract_parameters(full_text)

        if not parameters:
            raise HTTPException(
                status_code=400,
                detail="No laboratory parameters found."
            )

        validation_results = []

        # Find the report ID in PostgreSQL.
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id
                    FROM reports
                    WHERE filename = %s
                    ORDER BY id DESC
                    LIMIT 1
                    """,
                    (filename,)
                )

                report_record = cursor.fetchone()

            if not report_record:
                raise HTTPException(
                    status_code=404,
                    detail="Report record not found in database."
                )

            report_id = report_record[0]

        finally:
            connection.close()
        
        # Validate and save each parameter's status.
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:

                for parameter in parameters:
                    result = validate_parameter(parameter)

                    validation_status = result.get(
                        "status",
                        "REVIEW_REQUIRED"
                    )

                    cursor.execute(
                        """
                        UPDATE report_parameters
                        SET validation_status = %s
                        WHERE report_id = %s
                        AND parameter_name = %s
                        """,
                        (
                            validation_status,
                            report_id,
                            parameter.get("test_name")
                        )
                    )

                    validation_results.append({
                        "parameter": parameter,
                        "validation": result
                    })

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
        update_report_status(report_id, "validated")
        passed = sum(
            1 for item in validation_results
            if item["validation"].get("status") == "PASSED"
        )

        return {
            "message": "Medical validation completed and database updated.",
            "filename": filename,
            "report_id": report_id,
            "total_parameters": len(parameters),
            "passed": passed,
            "review_required": len(parameters) - passed,
            "results": validation_results
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Validation failed: {str(error)}"
        )

@app.post("/interpret-report/{filename}")
async def interpret_medical_report(filename: str):

    file_path = UPLOAD_DIR / Path(filename).name

    if not file_path.exists() or file_path.name != filename:
        raise HTTPException(
            status_code=404,
            detail="Uploaded report not found."
        )

    try:
        extraction_result = extract_document(str(file_path))
        full_text = extraction_result.get("full_text", "")

        if not full_text:
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted."
            )

        parameters = extract_parameters(full_text)

        if not parameters:
            raise HTTPException(
                status_code=400,
                detail="No laboratory parameters found."
            )

        report_data = {
            "filename": filename,
            "parameters": parameters
        }

        interpretation = interpret_report(report_data)

        return {
            "message": "Report interpretation completed.",
            "filename": filename,
            "interpretation": interpretation
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Interpretation failed: {str(error)}"
        )
from report_analyzer.ai_interpreter import prepare_validated_parameters


@app.post("/ai-explanation/{filename}")
async def generate_report_ai_explanation(filename: str):

    file_path = UPLOAD_DIR / Path(filename).name

    if not file_path.exists() or file_path.name != filename:
        raise HTTPException(
            status_code=404,
            detail="Uploaded report not found."
        )

    try:
        # Extract report text
        extraction_result = extract_document(str(file_path))
        full_text = extraction_result.get("full_text", "")

        if not full_text:
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted."
            )

        # Extract parameters
        parameters = extract_parameters(full_text)

        if not parameters:
            raise HTTPException(
                status_code=400,
                detail="No laboratory parameters found."
            )

        # Generate rule-based interpretation
        report_data = {
            "filename": filename,
            "parameters": parameters
        }

        interpretation = interpret_report(report_data)

        # Prepare only validated parameters
        validated_parameters = prepare_validated_parameters(
            interpretation
        )

        if not validated_parameters:
            raise HTTPException(
                status_code=400,
                detail="No validated parameters available for AI explanation."
            )

        # Generate RAG explanation
        explanation, knowledge = generate_rag_explanation(
            validated_parameters
        )

        # Check AI response
        safety_result = validate_ai_response(
            explanation,
            supporting_references=None
        )

        if not safety_result["approved"]:
            raise HTTPException(
                status_code=422,
                detail={
                    "message": "AI explanation requires manual review.",
                    "errors": safety_result["errors"]
                }
            )
        # Update report status after successful AI explanation.
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id
                    FROM reports
                    WHERE filename = %s
                    ORDER BY id DESC
                    LIMIT 1
                    """,
                    (filename,)
                )

                report_record = cursor.fetchone()

                if not report_record:
                    raise ValueError("Report record not found.")

                report_id = report_record[0]

            connection.commit()

        finally:
            connection.close()

        update_report_status(report_id, "completed")

        return {
            "message": "AI explanation generated successfully.",
            "filename": filename,
            "total_parameters": len(validated_parameters),
            "safety_status": safety_result["status"],
            "explanation": explanation,
            "retrieved_knowledge": knowledge,
            "disclaimer": (
                "This explanation is informational only. "
                "It is not a medical diagnosis or treatment recommendation. "
                "Consult a qualified healthcare professional."
            )
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"AI explanation failed: {str(error)}"
        )