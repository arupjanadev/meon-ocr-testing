import pytest
import requests

URL = "ocr.meon.co.in"
TOKEN_API = f"https://{URL}/get_token"
EXTRACT_AADHAAR_API = f"https://{URL}/extract_adhar_data"

class TokenGenerationError(Exception):
    '''Failed to generate token from OCR API'''

def generate_token() -> str:
    response = requests.post(TOKEN_API, json={
        "company_id": 19,
        "email": "meon@meon.co.in",
        "password": "meon@123"
    })

    if response.status_code != 200:
        raise TokenGenerationError

    data = response.json()
    if not data.get("success", False):
        raise TokenGenerationError

    token = data.get("token", "")
    if not token:
        raise TokenGenerationError

    return token

def test_aadhaar_data_extraction_api():
    token = generate_token()
    with open("files/aadhaar.jpg", "rb") as file:
        aadhaar_file = file.read()
    files = {"adharfile": aadhaar_file}
    response = requests.post(
        EXTRACT_AADHAAR_API, 
        files=files, 
        data={
            "req_id": "AadhaarTesting"
        }, 
        headers={
            "Authorization": "Bearer " + token
        }
    )

    if response.status_code != 200:
        pytest.fail(f"Response status code is {response.status_code}")

    response_body = response.json()

    assert response_body["success"] is True
    assert isinstance(response_body["transaction_id"], str)
    assert response_body["transaction_id"], "transaction_id should not be empty"
    
    @pytest.mark.parametrize(
        ("field", "expected_value"),
        [
            ("ocr_name", "Somnath Prasad Gupta"),
            ("ocr_dob", "12-02-2001"),
            ("ocr_gender", "MALE"),
            ("ocr_adhar_number", "4940 2351 3827"),
            ("ocr_pin_code", "412307"),
            ("ocr_father_name", ""),
            ("ocr_address", (
                "Ram Kripal Prasad, Flat No- 204, Shaurya Square Apartment, "
                "Opposite Srinath Agro, Mhasoba Wasti, Manjari Budruk, Pune, "
                "Maharashtra - 412307"
                )
            )
        ],
    )
    def test_extracted_fields(response_body, field, expected_value):
        assert response_body["extracted_data"][field] == expected_value
    
