"""The extracted form in the README's JSON shape. Field descriptions are sent to the model."""

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class CamelCaseModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class DateParts(CamelCaseModel):
    day: str
    month: str
    year: str


class Address(CamelCaseModel):
    street: str
    house_number: str
    entrance: str
    apartment: str
    city: str
    postal_code: str
    po_box: str


class MedicalInstitutionFields(CamelCaseModel):
    health_fund_member: str = Field(
        description="Name next to the ticked health fund box in section 5. Empty if none is ticked."
    )
    nature_of_accident: str = Field(description="Text written after 'מהות התאונה' in section 5.")
    medical_diagnoses: str = Field(description="Diagnoses written in the boxes in section 5.")


class ExtractedForm(CamelCaseModel):
    last_name: str
    first_name: str
    id_number: str = Field(
        description="All digits in the ID boxes, joined, check digit included. "
        "Copy every digit even if there are not exactly 9."
    )
    gender: str = Field(description="Label of the ticked gender box, as written.")
    date_of_birth: DateParts
    address: Address
    landline_phone: str = Field(description="Digits only, as written.")
    mobile_phone: str = Field(description="Digits only, as written.")
    job_type: str = Field(description="Text written after 'כאשר עבדתי ב' (where I worked).")
    date_of_injury: DateParts
    time_of_injury: str
    accident_location: str = Field(
        description="Label of the ticked accident location box. "
        "If the ticked box is 'other', the text written next to it."
    )
    accident_address: str
    accident_description: str
    injured_body_part: str
    signature: str = Field(
        description="Text written on the signature line. The printed X mark is not a signature."
    )
    form_filling_date: DateParts
    form_receipt_date_at_clinic: DateParts
    medical_institution_fields: MedicalInstitutionFields
