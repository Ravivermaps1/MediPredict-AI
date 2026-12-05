
# report_analyzer/report_config.py

"""
Configuration for synthetic medical report generation.

IMPORTANT:
All reference intervals in this file are illustrative
software-testing values, NOT clinical reference standards.
"""

REPORT_CONFIG = {
    "CBC": {
        "title": "Complete Blood Count",
        "tests": {
            "Hemoglobin": {
                "unit": "g/dL",
                "low": 12.0,
                "high": 17.0,
                "decimals": 1
            },
            "WBC": {
                "unit": "10^3/uL",
                "low": 4.0,
                "high": 11.0,
                "decimals": 1
            },
            "RBC": {
                "unit": "10^6/uL",
                "low": 4.0,
                "high": 6.0,
                "decimals": 2
            },
            "Platelets": {
                "unit": "10^3/uL",
                "low": 150.0,
                "high": 450.0,
                "decimals": 1
            },
            "Hematocrit": {
                "unit": "%",
                "low": 36.0,
                "high": 50.0,
                "decimals": 1
            }
        }
    },

    "GLUCOSE": {
        "title": "Glucose Profile",
        "tests": {
            "Fasting Glucose": {
                "unit": "mg/dL",
                "low": 70.0,
                "high": 99.0,
                "decimals": 1
            },
            "HbA1c": {
                "unit": "%",
                "low": 4.0,
                "high": 5.6,
                "decimals": 1
            }
        }
    },

    "LIPID": {
        "title": "Lipid Profile",
        "tests": {
            "Total Cholesterol": {
                "unit": "mg/dL",
                "low": 125.0,
                "high": 200.0,
                "decimals": 1
            },
            "HDL": {
                "unit": "mg/dL",
                "low": 40.0,
                "high": 80.0,
                "decimals": 1
            },
            "LDL": {
                "unit": "mg/dL",
                "low": 0.0,
                "high": 100.0,
                "decimals": 1
            },
            "Triglycerides": {
                "unit": "mg/dL",
                "low": 0.0,
                "high": 150.0,
                "decimals": 1
            }
        }
    },

    "THYROID": {
        "title": "Thyroid Profile",
        "tests": {
            "TSH": {
                "unit": "mIU/L",
                "low": 0.4,
                "high": 4.0,
                "decimals": 2
            },
            "T3": {
                "unit": "ng/mL",
                "low": 0.8,
                "high": 2.0,
                "decimals": 2
            },
            "T4": {
                "unit": "ug/dL",
                "low": 5.0,
                "high": 12.0,
                "decimals": 1
            }
        }
    },

    "KIDNEY": {
        "title": "Kidney Function Test",
        "tests": {
            "Creatinine": {
                "unit": "mg/dL",
                "low": 0.6,
                "high": 1.3,
                "decimals": 2
            },
            "Urea": {
                "unit": "mg/dL",
                "low": 15.0,
                "high": 40.0,
                "decimals": 1
            },
            "BUN": {
                "unit": "mg/dL",
                "low": 7.0,
                "high": 20.0,
                "decimals": 1
            }
        }
    },

    "LIVER": {
        "title": "Liver Function Test",
        "tests": {
            "ALT": {
                "unit": "U/L",
                "low": 7.0,
                "high": 56.0,
                "decimals": 1
            },
            "AST": {
                "unit": "U/L",
                "low": 10.0,
                "high": 40.0,
                "decimals": 1
            },
            "Bilirubin": {
                "unit": "mg/dL",
                "low": 0.1,
                "high": 1.2,
                "decimals": 2
            },
            "Albumin": {
                "unit": "g/dL",
                "low": 3.5,
                "high": 5.0,
                "decimals": 1
            }
        }
    }
}


if __name__ == "__main__":
    print("=" * 55)
    print("MEDIPREDICT AI - REPORT CONFIGURATION")
    print("=" * 55)

    for category, details in REPORT_CONFIG.items():
        print(f"\nCategory: {category}")
        print(f"Title: {details['title']}")

        for test_name, spec in details["tests"].items():
            print(
                f"  {test_name}: "
                f"{spec['low']} - {spec['high']} "
                f"{spec['unit']}"
            )

    print("\nTotal categories:", len(REPORT_CONFIG))
    print("Configuration loaded successfully!")
