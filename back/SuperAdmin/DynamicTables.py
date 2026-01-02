import pandas as pd
from django.db.models import Q
from django.utils.text import slugify
import re
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db import connection, transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import HttpResponse
from rest_framework.permissions import AllowAny, IsAuthenticated

from SuperAdmin.models import SuperAdmin
from ServiceProvider.models import MainUser
from .serializers import DynamicTableColumnFetchSerializer 
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser


#1
# class DynamicTableView(APIView):
#     def post(self, request):
#         module_id = request.data.get('module_id')
#         module_name = request.data.get('module_name')
#         form_data = request.data.get('data', {})
#         user_id = request.data.get('created_by')

#         if not module_id or not module_name or not form_data:
#             return Response({"error": "Missing module_id, module_name, or data"}, status=status.HTTP_400_BAD_REQUEST)

#         # Validate user
#         user = None
#         is_admin = False
#         is_superadmin = False

#         try:
#             user = MainUser.objects.get(id=user_id)
#             is_admin = True
#         except MainUser.DoesNotExist:
#             try:
#                 user = SuperAdmin.objects.get(id=user_id)
#                 is_superadmin = True
#             except SuperAdmin.DoesNotExist:
#                 return Response({'error': 'Invalid user ID.'}, status=status.HTTP_400_BAD_REQUEST)

#         # Prepare the table name
#         table_name = f"dynamic_{module_name.lower()}_{module_id.replace('-', '_')}"
        
#         # Sanitize and extend data
#         sanitized_data = {self.sanitize_column_name(k): v for k, v in form_data.items()}
#         sanitized_data["created_by"] = str(user_id)
#         sanitized_data["is_admin"] = str(is_admin)
#         sanitized_data["is_superadmin"] = str(is_superadmin)
#        # Handle is_primary logic
#         is_primary = str(form_data.get('is_primary', 'false')).lower() == 'true'
#         sanitized_data['is_primary'] = str(is_primary)

#         # Ensure the schema and insert the data
#         self.ensure_table_schema(table_name, sanitized_data)

#         # ✅ Ensure only one primary field per table
#         if is_primary:
#             with connection.cursor() as cursor:
#                 cursor.execute(f'''
#                     UPDATE "{table_name}"
#                     SET is_primary = 'False'
#                     WHERE is_primary = 'True';
#                 ''')
#             transaction.commit()

#         # Ensure the schema and insert the data
#         self.ensure_table_schema(table_name, sanitized_data)

#         if self.record_exists(table_name, sanitized_data):
#             return Response({"error": "A record with similar values already exists"}, status=status.HTTP_409_CONFLICT)

#         record_id = self.insert_into_dynamic_table(table_name, sanitized_data)

#         if record_id:
#             return Response({"message": "Data inserted successfully", "record_id": record_id}, status=status.HTTP_201_CREATED)
#         else:
#             return Response({"error": "Failed to insert data"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

#     def ensure_table_schema(self, table_name, data):
#         with connection.cursor() as cursor:
#             # Create table if not exists
#             cursor.execute(f"""
#                 CREATE TABLE IF NOT EXISTS "{table_name}" (
#                     id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
#                     created_at TIMESTAMP DEFAULT NOW(),
#                     updated_at TIMESTAMP DEFAULT NOW()
#                 );
#             """)
#             transaction.commit()

#             # Check existing columns
#             cursor.execute(f"""
#                 SELECT column_name FROM information_schema.columns 
#                 WHERE table_name = %s AND table_schema = 'public';
#             """, [table_name])
#             existing_columns = {row[0] for row in cursor.fetchall()}

#             #1 Add missing columns
#             # for column in data.keys():
#             #     if column not in existing_columns:
#             #         cursor.execute(f'ALTER TABLE "{table_name}" ADD COLUMN "{column}" TEXT;')
#             # Add missing columns with appropriate types
#             for column, value in data.items():
#                 if column not in existing_columns:
#                     # Decide column type
#                     if column == "is_primary":
#                         column_type = "BOOLEAN"
#                     elif column in ["is_admin", "is_superadmin"]:
#                         column_type = "BOOLEAN"
#                     elif isinstance(value, bool):
#                         column_type = "BOOLEAN"
#                     else:
#                         column_type = "TEXT"
#                     # Add column
#                     cursor.execute(f'ALTER TABLE "{table_name}" ADD COLUMN "{column}" {column_type};')

#             transaction.commit()

#     def record_exists(self, table_name, data):
#         with connection.cursor() as cursor:
#             keys = list(data.keys())
#             values = list(data.values())
#             conditions = ' AND '.join([f'"{key}" = %s' for key in keys])
#             query = f'SELECT EXISTS (SELECT 1 FROM "{table_name}" WHERE {conditions});'
#             cursor.execute(query, values)
#             return cursor.fetchone()[0]

#     def insert_into_dynamic_table(self, table_name, data):
#         with connection.cursor() as cursor:
#             keys = list(data.keys())
#             values = list(data.values())
#             columns = ', '.join([f'"{key}"' for key in keys])
#             placeholders = ', '.join(['%s'] * len(values))
#             query = f'INSERT INTO "{table_name}" ({columns}) VALUES ({placeholders}) RETURNING id;'
#             try:
#                 cursor.execute(query, values)
#                 result = cursor.fetchone()
#                 return result[0] if result else None
#             except Exception as e:
#                 print("Database insert error:", str(e))
#                 return None

#     def sanitize_column_name(self, column_name):
#         return re.sub(r'[^a-zA-Z0-9_]', '_', column_name).lower()


class DynamicTableView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        module_id = request.data.get('module_id')
        module_name = request.data.get('module_name')
        form_data = request.data.get('data', {})
        user_id = request.data.get('created_by')

        if not module_id or not module_name or not form_data:
            return Response({"error": "Missing module_id, module_name, or data"}, status=status.HTTP_400_BAD_REQUEST)

        # Validate user
        user = None
        is_admin = False
        is_superadmin = False

        try:
            user = MainUser.objects.get(id=user_id)
            is_admin = True
        except MainUser.DoesNotExist:
            try:
                user = SuperAdmin.objects.get(id=user_id)
                is_superadmin = True
            except SuperAdmin.DoesNotExist:
                return Response({'error': 'Invalid user ID.'}, status=status.HTTP_400_BAD_REQUEST)

        # Prepare the table name
        table_name = f"dynamic_{module_name.lower()}_{module_id.replace('-', '_')}"

        # Sanitize and extend data
        sanitized_data = {self.sanitize_column_name(k): v for k, v in form_data.items()}

        # Determine boolean values
        # is_primary = str(form_data.get('is_primary', 'false')).lower() == 'true'

        sanitized_data["created_by"] = str(user_id)
        sanitized_data["is_admin"] = is_admin
        sanitized_data["is_superadmin"] = is_superadmin
        # sanitized_data["is_primary"] = is_primary

        # Ensure table schema
        self.ensure_table_schema(table_name, sanitized_data)
        transaction.commit()

        # Prevent duplicate entry
        if self.record_exists(table_name, sanitized_data):
            return Response({"error": "A record with similar values already exists"}, status=status.HTTP_409_CONFLICT)

        # Insert the data
        record_id = self.insert_into_dynamic_table(table_name, sanitized_data)

        if record_id:
            return Response({"message": "Data inserted successfully", "record_id": record_id}, status=status.HTTP_201_CREATED)
        else:
            return Response({"error": "Failed to insert data"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def ensure_table_schema(self, table_name, data):
        with connection.cursor() as cursor:
            # Create table if not exists
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS "{table_name}" (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                );
            """)
            transaction.commit()

            # Check existing columns
            cursor.execute(f"""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = %s AND table_schema = 'public';
            """, [table_name])
            existing_columns = {row[0] for row in cursor.fetchall()}

            # Add missing columns with appropriate types
            for column, value in data.items():
                if column not in existing_columns:
                    if column in ["is_primary", "is_admin", "is_superadmin"]:
                        column_type = "BOOLEAN"
                    elif isinstance(value, bool):
                        column_type = "BOOLEAN"
                    else:
                        column_type = "TEXT"
                    cursor.execute(f'ALTER TABLE "{table_name}" ADD COLUMN "{column}" {column_type};')

            transaction.commit()

    def record_exists(self, table_name, data):
        with connection.cursor() as cursor:
            keys = list(data.keys())
            values = list(data.values())

            conditions = []
            casted_values = []

            for key, value in zip(keys, values):
                if isinstance(value, bool):
                    conditions.append(f'CAST("{key}" AS TEXT) = %s')
                    casted_values.append(str(value).lower())
                else:
                    conditions.append(f'"{key}" = %s')
                    casted_values.append(value)

            query = f'SELECT EXISTS (SELECT 1 FROM "{table_name}" WHERE {" AND ".join(conditions)});'
            cursor.execute(query, casted_values)
            return cursor.fetchone()[0]

    def insert_into_dynamic_table(self, table_name, data):
        with connection.cursor() as cursor:
            keys = list(data.keys())
            values = list(data.values())
            columns = ', '.join([f'"{key}"' for key in keys])
            placeholders = ', '.join(['%s'] * len(values))
            query = f'INSERT INTO "{table_name}" ({columns}) VALUES ({placeholders}) RETURNING id;'
            try:
                cursor.execute(query, values)
                result = cursor.fetchone()
                return result[0] if result else None
            except Exception as e:
                print("Database insert error:", str(e))
                return None

    def sanitize_column_name(self, column_name):
        return re.sub(r'[^a-zA-Z0-9_]', '_', column_name).lower()


class DynamicTableUpdateView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def get_table_name(self, module_name, module_id):
        return f"dynamic_{module_name.lower()}_{module_id.replace('-', '_')}"

    def post(self, request):
        module_id = request.data.get('module_id')
        module_name = request.data.get('module_name')
        record_id = request.data.get('id')
        table_name = self.get_table_name(module_name, module_id)
        data = request.data.get("data", {})

        if not data:
            return Response({"error": "No data provided"}, status=status.HTTP_400_BAD_REQUEST)

        if self.record_exists(table_name, data, record_id):
            return Response({"message": "A record with similar values already exists"}, status=status.HTTP_409_CONFLICT)

        updates = ', '.join([f'"{key}" = %s' for key in data.keys()])
        values = list(data.values()) + [record_id]

        query = f'UPDATE "{table_name}" SET {updates}, updated_at = NOW() WHERE id = %s RETURNING id'

        try:
            with connection.cursor() as cursor:
                cursor.execute(query, values)
                if cursor.rowcount == 0:
                    return Response({"error": "Record not found"}, status=status.HTTP_404_NOT_FOUND)
            return Response({"message": "Record updated successfully"}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def record_exists(self, table_name, data, exclude_id=None):
        with connection.cursor() as cursor:
            conditions = ' AND '.join([f'"{key}" = %s' for key in data.keys()])
            query = f'SELECT EXISTS (SELECT 1 FROM {table_name} WHERE {conditions}'
            values = list(data.values())
            if exclude_id:
                query += ' AND id != %s'
                values.append(exclude_id)
            query += ')'
            cursor.execute(query, values)
            return cursor.fetchone()[0]


class DynamicTableDeleteView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def get_table_name(self, module_name, module_id):
        return f"dynamic_{module_name.lower()}_{module_id.replace('-', '_')}"

    def post(self, request):
        module_id = request.data.get('module_id')
        module_name = request.data.get('module_name')
        record_id = request.data.get('id')
        """Delete a specific record"""
        table_name = self.get_table_name(module_name, module_id)

        try:
            with connection.cursor() as cursor:
                cursor.execute(f'DELETE FROM "{table_name}" WHERE id = %s', [record_id])
                if cursor.rowcount == 0:
                    return Response({"error": "Record not found"}, status=status.HTTP_404_NOT_FOUND)
            return Response({"message": "Record deleted successfully"}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    

class DynamicTableFetchAll(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def get_table_name(self, module_name, module_id):
        return f"dynamic_{module_name.lower()}_{module_id.replace('-', '_')}"

    def table_exists(self, table_name):
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = %s)", 
                [table_name]
            )
            return cursor.fetchone()[0]

    def post(self, request):
        print('req.data:', request.data)
        module_id = request.data.get('module_id')
        module_name = request.data.get('module_name')
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))
        user_id = str(request.data.get('created_by'))  # Ensure string for UUID matching

        if not module_id or not module_name or not user_id:
            return Response({"error": "module_id, module_name, and created_by are required"}, status=status.HTTP_400_BAD_REQUEST)

        table_name = self.get_table_name(module_name, module_id)

        if not self.table_exists(table_name):
            return Response({
                "detail": f"Table '{table_name}' does not exist", 
                "error": "No Data available, Click Add new to add data!"
            }, status=status.HTTP_204_NO_CONTENT)

        try:
            with connection.cursor() as cursor:
                # Fetch only rows created by this user or by any superadmin
                query = f'''
                    SELECT * FROM "{table_name}"
                    WHERE created_by = %s OR is_superadmin = 'True'
                    ORDER BY created_at DESC;
                '''
                cursor.execute(query, [user_id])
                columns = [col[0] for col in cursor.description]
                records = [dict(zip(columns, row)) for row in cursor.fetchall()]

            total_count = len(records)

            if page_size == -1:
                return Response({
                    'records': records,
                    'total_count': total_count,
                    'page': 1,
                    'pages': 1
                }, status=status.HTTP_200_OK)

            # Paginate
            paginator = Paginator(records, page_size)
            try:
                paginated_records = paginator.page(page)
            except PageNotAnInteger:
                paginated_records = paginator.page(1)
            except EmptyPage:
                paginated_records = paginator.page(paginator.num_pages)

            return Response({
                'records': list(paginated_records),
                'total_count': paginator.count,
                'page': page,
                'pages': paginator.num_pages
            }, status=status.HTTP_200_OK)
            

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DynamicTableFetchById(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def get_table_name(self, module_name, module_id):
        return f"dynamic_{module_name.lower()}_{module_id.replace('-', '_')}"

    def post(self, request):
        module_id = request.data.get('module_id')
        module_name = request.data.get('module_name')
        record_id = request.data.get('id')
        """Fetch a specific record"""
        table_name = self.get_table_name(module_name, module_id)
        
        try:
            with connection.cursor() as cursor:
                cursor.execute(f'SELECT * FROM "{table_name}" WHERE id = %s', [record_id])
                row = cursor.fetchone()
                if not row:
                    return Response({"error": "Record not found"}, status=status.HTTP_404_NOT_FOUND)
                columns = [col[0] for col in cursor.description]
                return Response(dict(zip(columns, row)), status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DynamicTableImportView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        """Handles file import into dynamic tables."""
        module_id = request.data.get("module_id")
        module_name = request.data.get("module_name")
        file = request.FILES.get("file")

        if not module_id or not module_name or not file:
            return Response({"error": "Missing module_id, module_name, or file"}, status=status.HTTP_400_BAD_REQUEST)

        # Generate table name
        table_name = f"dynamic_{module_name.lower()}_{module_id.replace('-', '_')}"

        # Read the file into a DataFrame
        try:
            if file.name.endswith(".csv"):
                df = pd.read_csv(file)
            elif file.name.endswith(".xlsx"):
                df = pd.read_excel(file, engine="openpyxl")
            else:
                return Response({"error": "Unsupported file format"}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": f"Failed to read file: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        # Sanitize column names and ensure schema
        sanitized_data = [self.sanitize_columns(row) for row in df.to_dict(orient="records")]
        if not sanitized_data:
            return Response({"error": "No valid data found in the file"}, status=status.HTTP_400_BAD_REQUEST)

        self.ensure_table_schema(table_name, sanitized_data[0])

        inserted_count, skipped_count = 0, 0

        for record in sanitized_data:
            if self.record_exists(table_name, record):
                skipped_count += 1
                continue  # Skip duplicate
            if self.insert_into_dynamic_table(table_name, record):
                inserted_count += 1

        return Response({
            "message": "Import completed",
            "inserted": inserted_count,
            "skipped": skipped_count
        }, status=status.HTTP_201_CREATED)

    def ensure_table_schema(self, table_name, data):
        """Ensure the dynamic table and columns exist."""
        with connection.cursor() as cursor:
            # Create table if not exists
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                );
            """)
            transaction.commit()

            # Fetch existing columns
            cursor.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{table_name}';")
            existing_columns = {row[0] for row in cursor.fetchall()}

            # Add missing columns
            for column in data.keys():
                if column not in existing_columns:
                    cursor.execute(f'ALTER TABLE {table_name} ADD COLUMN "{column}" TEXT;')
            transaction.commit()

    def record_exists(self, table_name, data):
        """Check if the record already exists."""
        with connection.cursor() as cursor:
            conditions = ' AND '.join([f'"{key}" = %s' for key in data.keys()])
            query = f'SELECT EXISTS (SELECT 1 FROM {table_name} WHERE {conditions})'
            cursor.execute(query, list(data.values()))
            return cursor.fetchone()[0]

    def insert_into_dynamic_table(self, table_name, data):
        """Insert a new record into the dynamic table."""
        with connection.cursor() as cursor:
            columns = ', '.join(f'"{key}"' for key in data.keys())
            values = ', '.join(['%s'] * len(data))
            query = f'INSERT INTO {table_name} ({columns}) VALUES ({values}) RETURNING id;'
            try:
                cursor.execute(query, list(data.values()))
                result = cursor.fetchone()
                return result[0] if result else None
            except Exception as e:
                print("Database insert error:", str(e))
                return None

    def sanitize_columns(self, record):
        """Sanitize column names for database compatibility."""
        sanitized_record = {}
        for key, value in record.items():
            clean_key = re.sub(r'[^a-zA-Z0-9_]', '_', key).lower()
            sanitized_record[clean_key] = str(value) if pd.notna(value) else None
        return sanitized_record
    

class DynamicTableExportView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        print('req.data', request.data)
        """Handles exporting data from a dynamic table."""
        module_id = request.data.get("module_id")
        module_name = request.data.get("module_name")
        file_format = request.data.get("format", "xlsx")  # Default to CSV
        print('module_id, module_name, file_format', module_id, module_name, file_format)

        if not module_id or not module_name:
            return Response({"error": "Missing module_id or module_name"}, status=status.HTTP_400_BAD_REQUEST)

        table_name = f"dynamic_{module_name.lower()}_{module_id.replace('-', '_')}"
        print('table_name', table_name)

        # Fetch data
        data = self.fetch_table_data(table_name)
        print('data', data)
        if not data:
            return Response({"error": "No data found or table does not exist"}, status=status.HTTP_404_NOT_FOUND)

        # Convert to DataFrame
        df = pd.DataFrame(data)

        # Return CSV or Excel file
        if file_format == "csv":
            return self.export_as_csv(df, table_name)
        elif file_format == "xlsx":
            return self.export_as_excel(df, table_name)
        else:
            return Response({"error": "Invalid format. Use 'csv' or 'xlsx'."}, status=status.HTTP_400_BAD_REQUEST)

    def fetch_table_data(self, table_name):
        """Fetch all data from the specified dynamic table."""
        with connection.cursor() as cursor:
            try:
                cursor.execute(f"SELECT * FROM {table_name}")
                columns = [col[0] for col in cursor.description]
                rows = cursor.fetchall()
                return [dict(zip(columns, row)) for row in rows]
            except Exception as e:
                print("Database fetch error:", str(e))
                return None

    def export_as_csv(self, df, table_name):
        """Export DataFrame as a CSV file."""
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{table_name}.csv"'
        df.to_csv(response, index=False)
        return response

    def export_as_excel(self, df, table_name):
        """Export DataFrame as an Excel file."""
        response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response["Content-Disposition"] = f'attachment; filename="{table_name}.xlsx"'
        
        with pd.ExcelWriter(response, engine="openpyxl") as writer:
            df.to_excel(writer, index=False)
        
        return response
    

class FetchAllDynamicTablesData(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def get_dynamic_table_names(self):
        """Return all dynamic table names matching pattern 'dynamic_*'"""
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name LIKE 'dynamic_%'
            """)
            return [row[0] for row in cursor.fetchall()]

    def fetch_table_data(self, table_name):
        with connection.cursor() as cursor:
            try:
                cursor.execute(f'SELECT * FROM "{table_name}" ORDER BY created_at DESC')
                columns = [col[0] for col in cursor.description]
                records = [dict(zip(columns, row)) for row in cursor.fetchall()]
                return records
            except Exception as e:
                return {"error": str(e)}

    def get(self, request):
        dynamic_tables = self.get_dynamic_table_names()
        aggregated_data = {}

        for table in dynamic_tables:
            # Extract module_name and module_id from the table name
            # Example: dynamic_vitals_abc123_xyz
            match = re.match(r'dynamic_(.+)_([a-z0-9_]+)', table)
            if match:
                module_name = match.group(1)
                module_id = match.group(2)
            else:
                module_name = "unknown"
                module_id = "unknown"

            table_data = self.fetch_table_data(table)
            aggregated_data[table] = {
                "module_name": module_name,
                "module_id": module_id,
                "records": table_data
            }

        return Response({
            "data": aggregated_data,
            "total_tables": len(dynamic_tables)
        }, status=status.HTTP_200_OK)
    

class DynamicTableColumnFetchAPIView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        serializer = DynamicTableColumnFetchSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        table_name = serializer.validated_data['table_name']
        columns = serializer.validated_data['columns']

        # 🛡️ Basic table name and column validation
        if not re.match(r'^[a-zA-Z0-9_]+$', table_name):
            return Response({"error": "Invalid table name"}, status=400)
        if not all(re.match(r'^[a-zA-Z0-9_]+$', col) for col in columns):
            return Response({"error": "Invalid column name(s)"}, status=400)

        try:
            with connection.cursor() as cursor:
                col_str = ', '.join([f'"{col}"' for col in columns])
                query = f'SELECT {col_str} FROM "{table_name}"'
                cursor.execute(query)
                rows = cursor.fetchall()
                data = [dict(zip(columns, row)) for row in rows]
                return Response({"data": data})
        except Exception as e:
            return Response({"error": str(e)}, status=500)
    
