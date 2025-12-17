# prepare_data_postgres_fixed.py
import pandas as pd
import psycopg2  # type: ignore
from psycopg2.extras import execute_values  # type: ignore
import numpy as np

# بيانات الاتصال بقاعدة PostgreSQL
DB_CONFIG = {
    'host': 'localhost',
    'database': 'KGraph_TTS',
    'user': 'postgres',
    'password': '9011',  # تأكد من صحة كلمة المرور
    'port': '5432'
}

excel_file = 'TTS_Domain_Data.xlsx'

sheets = [
    'Area', 'Manufacturer', 'Package', 'Ticket', 
    'DSLType', 'ServiceNumber', 'Team', 'Priority',
    'Status', 'Category', 'Modem', 'BRAS',
    'SupportAgent', 'Customers', 'Escalation', 'Compensation'
]

def clean_column_name(col):
    """تنظيف أسماء الأعمدة للتوافق مع PostgreSQL"""
    if not isinstance(col, str):
        col = str(col)
    
    col = col.lower().strip()
    replacements = {
        ' ': '_', '-': '_', '.': '_',
        '(': '', ')': '', '[': '', ']': '',
        '{': '', '}': '', '/': '_', '\\': '_'
    }
    
    for old, new in replacements.items():
        col = col.replace(old, new)
    
    # إزالة أحرف غير مرغوب فيها
    col = ''.join(c for c in col if c.isalnum() or c == '_')
    
    # التأكد من عدم بدء الاسم برقم
    if col and col[0].isdigit():
        col = 'col_' + col
    
    # إذا كان الاسم فارغاً بعد التنظيف
    if not col:
        col = 'unnamed_column'
    
    return col

def get_postgres_type(dtype, sample_value):
    """تحديد نوع البيانات المناسب لـ PostgreSQL"""
    if pd.api.types.is_integer_dtype(dtype):
        return 'BIGINT'
    elif pd.api.types.is_float_dtype(dtype):
        return 'DOUBLE PRECISION'
    elif pd.api.types.is_bool_dtype(dtype):
        return 'BOOLEAN'
    elif pd.api.types.is_datetime64_any_dtype(dtype):
        return 'TIMESTAMP'
    elif pd.api.types.is_string_dtype(dtype):
        # حساب أقصى طول للنصوص في العمود
        max_len = 255  # افتراضي
        if sample_value is not None:
            try:
                str_len = len(str(sample_value))
                if str_len > 255:
                    return 'TEXT'
            except:
                pass
        return f'VARCHAR({max_len})'
    else:
        return 'TEXT'

def main():
    """الدالة الرئيسية"""
    conn = None
    cursor = None
    
    try:
        # التحقق من وجود ملف Excel
        import os
        if not os.path.exists(excel_file):
            print(f"❌ Error: Excel file '{excel_file}' not found!")
            print(f"Current directory: {os.getcwd()}")
            return
        
        print(f"✅ Found Excel file: {excel_file}")
        
        # الاتصال بقاعدة البيانات
        print(f"🔗 Connecting to PostgreSQL: {DB_CONFIG['database']}")
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # اختبار الاتصال
        cursor.execute("SELECT version()")
        print(f"✅ Connected to: {cursor.fetchone()[0].split(',')[0]}")
        
        print(f"\n📋 Processing {len(sheets)} sheets...")
        print("="*60)
        
        success_count = 0
        
        for sheet in sheets:
            print(f"\n📄 Processing: {sheet}")
            print("-" * 40)
            
            try:
                # قراءة البيانات من Excel
                df = pd.read_excel(excel_file, sheet_name=sheet)
                print(f"  ✓ Rows: {len(df):,}, Columns: {len(df.columns)}")
                
                if len(df) == 0:
                    print(f"  ⚠️  Sheet is empty, skipping...")
                    continue
                
                # تنظيف أسماء الأعمدة
                original_cols = df.columns.tolist()
                df.columns = [clean_column_name(col) for col in df.columns]
                
                if original_cols != df.columns.tolist():
                    print(f"  ✓ Column names cleaned")
                
                # استبدال NaN بـ None
                df = df.replace({np.nan: None})
                
                # اسم الجدول
                table_name = sheet.lower()
                
                # ============================================
                # **التعديل الرئيسي هنا: استخدام CREATE TABLE IF NOT EXISTS**
                # ============================================
                
                # إنشاء استعلام CREATE TABLE ديناميكياً
                columns_def = []
                for col, dtype in zip(df.columns, df.dtypes):
                    sample_value = None
                    for val in df[col]:
                        if val is not None:
                            sample_value = val
                            break
                    
                    col_type = get_postgres_type(dtype, sample_value)
                    columns_def.append(f"{col} {col_type}")
                
                # **استبدال DROP TABLE بـ CREATE TABLE IF NOT EXISTS**
                create_table_sql = f"""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    {', '.join(columns_def)}
                )
                """
                
                cursor.execute(create_table_sql)
                
                # ============================================
                # **تعديل آخر: TRUNCATE بدلاً من DROP**
                # ============================================
                
                # إفراغ الجدول إذا كان يحتوي على بيانات قديمة
                cursor.execute(f"TRUNCATE TABLE {table_name} CASCADE")
                
                # إدراج البيانات
                if len(df) > 0:
                    columns = ', '.join(df.columns)
                    
                    # تحويل DataFrame إلى قائمة من الصفوف
                    data_tuples = []
                    for _, row in df.iterrows():
                        # تحويل pandas Timestamp إلى Python datetime
                        row_data = []
                        for val in row:
                            if pd.isna(val):
                                row_data.append(None)
                            elif isinstance(val, pd.Timestamp):
                                row_data.append(val.to_pydatetime())
                            else:
                                row_data.append(val)
                        data_tuples.append(tuple(row_data))
                    
                    # استخدام execute_values للإدخال بكفاءة
                    execute_values(
                        cursor, 
                        f"INSERT INTO {table_name} ({columns}) VALUES %s", 
                        data_tuples,
                        page_size=1000
                    )
                
                # التحقق من عدد الصفوف المدرجة
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                row_count = cursor.fetchone()[0]
                
                print(f"  ✅ Table '{table_name}': {row_count:,} rows")
                success_count += 1
                
            except Exception as e:
                print(f"  ❌ Error processing {sheet}: {str(e)[:100]}...")
                conn.rollback()  # التراجع عن التغييرات لهذا الجدول فقط
                continue
        
        # حفظ التغييرات النهائية
        conn.commit()
        
        print(f"\n" + "="*60)
        print("DATA TRANSFER COMPLETE")
        print("="*60)
        print(f"Successfully processed: {success_count}/{len(sheets)} sheets")
        
        if success_count > 0:
            print(f"\n📊 Database summary:")
            try:
                cursor.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public'
                    ORDER BY table_name
                """)
                
                for table in cursor.fetchall():
                    cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
                    count = cursor.fetchone()[0]
                    print(f"   • {table[0]}: {count:,} rows")
                    
            except Exception as e:
                print(f"   Could not get table stats: {e}")
        
        print(f"\n✅ Data transferred to PostgreSQL successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        if conn:
            conn.rollback()
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
            print(f"\n🔌 Database connection closed.")

if __name__ == "__main__":
    main()