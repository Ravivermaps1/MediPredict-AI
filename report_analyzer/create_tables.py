
from report_analyzer.database import get_db_connection


def create_tables():
    """Create database tables for MediPredict AI."""

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reports (
                    id SERIAL PRIMARY KEY,
                    filename VARCHAR(255) NOT NULL,
                    file_type VARCHAR(20),
                    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    processing_status VARCHAR(50) DEFAULT 'uploaded'
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS report_parameters (
                    id SERIAL PRIMARY KEY,
                    report_id INTEGER NOT NULL,
                    parameter_name VARCHAR(100) NOT NULL,
                    parameter_value NUMERIC,
                    unit VARCHAR(50),
                    reference_range VARCHAR(100),
                    interpretation VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                    CONSTRAINT fk_report
                        FOREIGN KEY (report_id)
                        REFERENCES reports(id)
                        ON DELETE CASCADE
                );
            """)

        connection.commit()

        print("Reports table created successfully.")
        print("Report parameters table created successfully.")

    finally:
        connection.close()


if __name__ == "__main__":
    create_tables()
