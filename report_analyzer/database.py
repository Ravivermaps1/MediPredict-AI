
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_db_connection():
    """Create and return a PostgreSQL database connection."""

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL is not configured in .env")

    connection = psycopg.connect(database_url)

    return connection


def save_report_parameters(report_id, parameters):
    """Save extracted report parameters into PostgreSQL."""

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            for parameter in parameters:

                
                cursor.execute(
                    """
                    INSERT INTO report_parameters (
                        report_id,
                        parameter_name,
                        parameter_value,
                        unit,
                        reference_low,
                        reference_high,
                        flag,
                        extraction_status
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)

                    ON CONFLICT (report_id, parameter_name)
                    DO UPDATE SET
                        parameter_value = EXCLUDED.parameter_value,
                        unit = EXCLUDED.unit,
                        reference_low = EXCLUDED.reference_low,
                        reference_high = EXCLUDED.reference_high,
                        flag = EXCLUDED.flag,
                        extraction_status = EXCLUDED.extraction_status
                    """,
                    (
                        report_id,
                        parameter.get("test_name"),
                        parameter.get("value"),
                        parameter.get("unit"),
                        parameter.get("reference_low"),
                        parameter.get("reference_high"),
                        parameter.get("flag"),
                        parameter.get("extraction_status"),
                    )
                )


        connection.commit()

        return len(parameters)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def update_report_status(report_id, status):
    """Update the processing status of a report."""

    allowed_statuses = {
        "uploaded",
        "extracted",
        "validated",
        "completed",
        "review_required",
        "failed"
    }

    if status not in allowed_statuses:
        raise ValueError("Invalid report processing status.")

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE reports
                SET processing_status = %s
                WHERE id = %s
                """,
                (status, report_id)
            )

            if cursor.rowcount == 0:
                raise ValueError("Report ID not found.")

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
