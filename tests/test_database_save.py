
from report_analyzer.database import (
    get_db_connection,
    save_report_parameters
)


def test_save_report_parameters():

    report_id = 1

    sample_parameters = [
        {
            "test_name": "Hemoglobin",
            "value": 12.0,
            "unit": "g/dL",
            "reference_low": 12.0,
            "reference_high": 17.0,
            "flag": "NORMAL",
            "extraction_status": "EXTRACTED"
        },
        {
            "test_name": "RBC",
            "value": 6.47,
            "unit": "10^6/uL",
            "reference_low": 4.0,
            "reference_high": 6.0,
            "flag": "HIGH",
            "extraction_status": "EXTRACTED"
        }
    ]

    saved_count = save_report_parameters(
        report_id,
        sample_parameters
    )

    print(f"Successfully saved {saved_count} parameters.")

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT parameter_name, parameter_value, flag
                FROM report_parameters
                WHERE report_id = %s
                ORDER BY id
                """,
                (report_id,)
            )

            results = cursor.fetchall()

            for row in results:
                print(row)

    finally:
        connection.close()


if __name__ == "__main__":
    test_save_report_parameters()
