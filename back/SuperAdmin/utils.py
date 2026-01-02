import pandas as pd
from django.http import HttpResponse
from .models import DynamicProperty, DynamicPropertyValue
from SuperAdmin.models import StaffRoles, StaffRolesAndPermissions


def export_dynamic_values(module_name, file_format='csv'):
    """Exports dynamic property values for a given module."""
    
    # Fetch dynamic properties for the module
    properties = DynamicProperty.objects.filter(module__name=module_name)
    
    
    if not properties.exists():
        return None, {"error": "No properties found for this module"}
    
    # Fetch dynamic values
    values = DynamicPropertyValue.objects.filter(property__module__name=module_name)
    
    
    # Prepare data for export
    data = []
    for value in values:
        row = {
            "id": str(value.id),
            "owner": value.owner.id if value.owner else "N/A",
            "created_at": value.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        }
        row[value.property.name] = value.value # Add dynamic property value
        data.append(row)
        
    df = pd.DataFrame(data)
    
    # Generate file
    if file_format == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{module_name}.csv"'
        df.to_csv(response, index=False)
    elif file_format == 'xlsm':
        from io import BytesIO
        output = BytesIO()
        df.to_excel(output, index=False, engine='openpyxl')
        output.seek(0)
        response - HttpResponse(output, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response['Content-Disposition'] = f'attachment; filename="{module_name}.xlsx'
    else:
        return None, {"error": "Unsupported file format"}
    
    return response, None


def import_dynamic_values(file, module_name):
    """Imports dynamic property values for a given module after checking for duplicates."""
    
    # Fetch module properties
    properties = DynamicProperty.objects.filter(module__name=module_name)
    property_map = {prop.name: prop for prop in properties}

    if not properties.exists():
        return {"error": "No dynamic properties found for this module"}, False

    # Read file
    if file.name.endswith('.csv'):
        df = pd.read_csv(file)
    elif file.name.endswith('.xlsx'):
        df = pd.read_excel(file, engine='openpyxl')
    else:
        return {"error": "Unsupported file format"}, False

    # Get existing values from the database
    existing_values = DynamicPropertyValue.objects.filter(
        property__module__name=module_name
    ).values("property_id", "value")

    # Convert existing values to a dictionary for quick lookup
    existing_map = {(str(val["property_id"]), str(val["value"])) for val in existing_values}

    # Store imported values
    new_values = []
    updated_values = []
    
    for _, row in df.iterrows():
        owner_id = row.get("owner", None)
        
        for column, value in row.items():
            if column in property_map:  # Only process known properties
                property_instance = property_map[column]
                value_str = str(value)  # Ensure value comparison works

                # Check if the value already exists in the database
                if (str(property_instance.id), value_str) in existing_map:
                    print(f"Skipping duplicate: {column} - {value}")  # Debugging log
                    continue  # Skip duplicate entries

                # Create new property value entry
                dynamic_value = DynamicPropertyValue(
                    property=property_instance,
                    owner_id=owner_id if owner_id else None,
                    value=value
                )
                new_values.append(dynamic_value)

    # Bulk insert new values
    if new_values:
        DynamicPropertyValue.objects.bulk_create(new_values)

    return {
        "message": f"Import completed. {len(new_values)} new values added.",
        "skipped": len(existing_values) - len(new_values)
    }, True

