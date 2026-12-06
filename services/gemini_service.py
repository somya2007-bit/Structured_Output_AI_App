from google import genai
from google.genai.errors import ClientError
import os
import json
from dotenv import load_dotenv
from pydantic import create_model, ValidationError

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def create_dynamic_model(schema):
    field_definitions = {}

    type_mapping = {
        "string": str,
        "integer": int,
        "number": float,
        "boolean": bool
    }

    for field_name, field_definition in schema.items():

        field_type = field_definition["type"]

        python_type = type_mapping[field_type]

        field_definitions[field_name] = (
            python_type,
            ...
        )

    return create_model(
        "DynamicResponseModel",
        **field_definitions
    )


def generate_ai_response(question: str, output_format: str = "json"):

    prompt = f"""
You are an intelligent structured-data AI system.

Your task is to understand the user's question and automatically
determine the most appropriate structure/schema for the information.

The user should NOT have to specify the category or schema.

First understand what the user is asking.

Examples:

1. Place-related question:
"Tell me about Delhi, Jaipur and Mumbai"

→ Detect this as place-related information.

For places, create useful fields such as:
- name
- location
- area_sq_km
- description

You may include other useful fields such as:
- country
- population
- type
- notable_features

2. Definition/object question:
"What is a katori?"

→ Detect this as a definition/object question.

Create an appropriate schema such as:
- term
- definition
- uses
- examples

3. Educational/concept question:
"Explain deadlock in operating systems"

→ Detect this as an educational/concept question.

Create an appropriate schema such as:
- topic
- definition
- explanation
- key_points
- examples

4. Comparison:
"Compare Python and C++"

→ Detect this as a comparison.

Create an appropriate comparison schema.

5. Calculation:
"Calculate 15% of 2400"

→ Detect this as a calculation.

Create an appropriate calculation schema.

IMPORTANT:

Do NOT use one fixed schema for every question.

Create the schema dynamically according to the user's question.

If the question contains multiple entities of the same type,
use the SAME schema for all entities so that the data remains
consistent.

SCHEMA FORMAT:

For every field in the generated schema, provide:

1. type
2. description

Allowed types are:

- string
- integer
- number
- boolean

Example:

"schema": {{
    "name": {{
        "type": "string",
        "description": "Name of the place"
    }},
    "area_sq_km": {{
        "type": "number",
        "description": "Geographical area in square kilometres"
    }}
}}

The "data" must follow the generated schema exactly.

For example, if a field has type "number", its value in the data
must be a number and not a descriptive string.

The final response must contain:

1. detected_type
2. schema
3. data

The schema must describe the fields selected for this
particular question.

The data must follow that schema.

Make sure the structure is consistent and valid.

User's question:
{question}

Requested output format:
{output_format}

The requested output format is only used by the application
to determine how the structured data should later be displayed.
Always return the internal result as valid JSON.

Return ONLY valid JSON.

Return this general structure:

{{
    "detected_type": "string",
    "schema": {{
        "field_name": {{
            "type": "string",
            "description": "description of field"
        }}
    }},
    "data": []
}}
"""

    try:

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={
                "response_mime_type": "application/json"
            }
        )

    except ClientError as error:

        if getattr(error, "code", None) == 429:

            return {
                "detected_type": "unknown",
                "schema": {},
                "data": [],
                "error": "AI request limit reached. Please try again later."
            }

        return {
            "detected_type": "unknown",
            "schema": {},
            "data": [],
            "error": "AI service error. Please try again later."
        }

    try:

        result = json.loads(response.text)

        if not isinstance(result, dict):
            raise ValueError("Response is not a JSON object.")

        if "detected_type" not in result:
            raise ValueError("Missing detected_type.")

        if "schema" not in result:
            raise ValueError("Missing schema.")

        if "data" not in result:
            raise ValueError("Missing data.")

        if not isinstance(result["schema"], dict):
            raise ValueError("Schema must be an object.")

        if not isinstance(result["data"], list):
            raise ValueError("Data must be a list.")

        allowed_types = {
            "string",
            "integer",
            "number",
            "boolean"
        }

        for field_name, field_definition in result["schema"].items():

            if not isinstance(field_definition, dict):
                raise ValueError(
                    f"Schema definition for '{field_name}' must be an object."
                )

            if "type" not in field_definition:
                raise ValueError(
                    f"Schema field '{field_name}' is missing its type."
                )

            if "description" not in field_definition:
                raise ValueError(
                    f"Schema field '{field_name}' is missing its description."
                )

            if field_definition["type"] not in allowed_types:
                raise ValueError(
                    f"Invalid type '{field_definition['type']}' "
                    f"for field '{field_name}'."
                )

        DynamicModel = create_dynamic_model(result["schema"])

        validated_data = []

        for item in result["data"]:

            validated_item = DynamicModel.model_validate(item)

            validated_data.append(
                validated_item.model_dump()
            )

        result["data"] = validated_data

        return result

    except (json.JSONDecodeError, ValueError, ValidationError) as error:

        return {
            "detected_type": "unknown",
            "schema": {},
            "data": [],
            "error": f"Invalid structured response: {str(error)}"
        }