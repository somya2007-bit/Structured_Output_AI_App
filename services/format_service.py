import csv
import io


def convert_to_csv(data):
    if not data:
        return ""

    output = io.StringIO()

    fieldnames = data[0].keys()

    writer = csv.DictWriter(
        output,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(data)

    return output.getvalue()


def convert_to_table(data):
    if not data:
        return []

    return data


def format_response(result, output_format):

    if output_format == "json":
        return result

    if output_format == "table":
        result["data"] = convert_to_table(result["data"])
        return result

    if output_format == "csv":
        result["csv_data"] = convert_to_csv(result["data"])
        return result

    return result