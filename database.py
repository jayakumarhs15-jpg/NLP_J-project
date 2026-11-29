import sqlite3
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from config import Config

# ==============================================================================
# EXPRESSION & QUERY ENGINE (ZERO-DEPENDENCY ORM)
# ==============================================================================
class BinaryExpr:
    def __init__(self, col, op, val):
        self.col = col
        self.op = op
        self.val = val

    def to_sql(self):
        if self.val is None:
            if self.op in ["=", "=="]:
                return f"{self.col} IS NULL", []
            else:
                return f"{self.col} IS NOT NULL", []
        return f"{self.col} {self.op} ?", [self.val]

    def __or__(self, other):
        return OrExpr(self, other)

    def __and__(self, other):
        return AndExpr(self, other)

class OrExpr:
    def __init__(self, left, right):
        self.left = left
        self.right = right

    def to_sql(self):
        s1, p1 = self.left.to_sql()
        s2, p2 = self.right.to_sql()
        return f"({s1} OR {s2})", p1 + p2

    def __or__(self, other):
        return OrExpr(self, other)

    def __and__(self, other):
        return AndExpr(self, other)

class AndExpr:
    def __init__(self, left, right):
        self.left = left
        self.right = right

    def to_sql(self):
        s1, p1 = self.left.to_sql()
        s2, p2 = self.right.to_sql()
        return f"({s1} AND {s2})", p1 + p2

    def __or__(self, other):
        return OrExpr(self, other)

    def __and__(self, other):
        return AndExpr(self, other)

class Column:
    def __init__(self, name):
        self.name = name

    def __eq__(self, other):
        return BinaryExpr(self.name, "=", other)

    def __ne__(self, other):
        return BinaryExpr(self.name, "!=", other)

    def __gt__(self, other):
        return BinaryExpr(self.name, ">", other)

    def __lt__(self, other):
        return BinaryExpr(self.name, "<", other)

    def __ge__(self, other):
        return BinaryExpr(self.name, ">=", other)

    def __le__(self, other):
        return BinaryExpr(self.name, "<=", other)

    def desc(self):
        return f"{self.name} DESC"

    def asc(self):
        return f"{self.name} ASC"

class ModelMeta(type):
    def __getattr__(cls, item):
        return Column(item)

class AliasProperty:
    def __init__(self, target_col, default=None):
        self.target_col = target_col
        self.default = default

    def __get__(self, instance, owner):
        if instance is None:
            return Column(self.target_col)
        return getattr(instance, self.target_col, self.default)

    def __set__(self, instance, value):
        setattr(instance, self.target_col, value)

class BaseModel(metaclass=ModelMeta):
    _table = ""
    _pk = "id"

    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

    def to_dict(self):
        d = {}
        for k, v in self.__dict__.items():
            if not k.startswith("_"):
                if isinstance(v, datetime):
                    d[k] = v.isoformat()
                else:
                    d[k] = v
        if hasattr(self, "record_id") and "record_id" not in d:
            d["record_id"] = self.record_id
        if hasattr(self, "request_id") and "request_id" not in d:
            d["request_id"] = self.request_id
        if hasattr(self, "reading_id") and "reading_id" not in d:
            d["reading_id"] = self.reading_id
        if hasattr(self, "app_id") and "app_id" not in d:
            d["app_id"] = self.app_id
        if hasattr(self, "module_name") and "module_name" not in d:
            d["module_name"] = self.module_name
        return d

# Model Definitions
class Farmer(BaseModel):
    _table = "farmers"
    _pk = "farmer_id"

class Farm(BaseModel):
    _table = "farms"
    _pk = "farm_id"

class CropDamageRecord(BaseModel):
    _table = "crop_damage_records"
    _pk = "damage_id"
    record_id = AliasProperty("damage_id")

class Labourer(BaseModel):
    _table = "labourers"
    _pk = "worker_id"
    labourer_id = AliasProperty("worker_id")

class LabourRequest(BaseModel):
    _table = "labour_requests"
    _pk = "labour_id"
    request_id = AliasProperty("labour_id")
    max_daily_wage = AliasProperty("offered_wage", default=450)

class StorageBatch(BaseModel):
    _table = "storage_batches"
    _pk = "batch_id"
    estimated_remaining_days = AliasProperty("estimated_remaining_storage_days")

class InputProduct(BaseModel):
    _table = "input_products"
    _pk = "product_id"

class InputApplication(BaseModel):
    _table = "input_applications"
    _pk = "application_id"
    app_id = AliasProperty("application_id")
    quantity = AliasProperty("application_quantity", default=0)
    unit = AliasProperty("application_unit", default="")
    verification_status = AliasProperty("compatibility_status", default="Verified")

class AgriculturalResidue(BaseModel):
    _table = "agricultural_residues"
    _pk = "residue_id"

class Equipment(BaseModel):
    _table = "equipment"
    _pk = "equipment_id"
    failure_risk = AliasProperty("failure_probability_label", default="Low")

class MaintenanceRecord(BaseModel):
    _table = "maintenance_records"
    _pk = "record_id"

class Vehicle(BaseModel):
    _table = "vehicles"
    _pk = "vehicle_id"

class TransportationRequest(BaseModel):
    _table = "transportation_requests"
    _pk = "transport_id"

class WaterQualityReading(BaseModel):
    _table = "water_quality_readings"
    _pk = "water_reading_id"
    reading_id = AliasProperty("water_reading_id")

class Notification(BaseModel):
    _table = "notifications"
    _pk = "notification_id"
    module_name = AliasProperty("module_source", default="system")

class GovernmentScheme(BaseModel):
    _table = "government_schemes"
    _pk = "scheme_id"
    scheme_name = AliasProperty("title", default="")
    benefits_summary = AliasProperty("description", default="")
    eligibility_criteria = AliasProperty("eligibility", default="")
    official_portal_url = AliasProperty("application_url", default="")
    last_verified_date = AliasProperty("updated_date", default="")

class VoiceInteraction(BaseModel):
    _table = "voice_interactions"
    _pk = "voice_id"
    transcribed_text = AliasProperty("spoken_text", default="")
    synthesized_response = AliasProperty("assistant_reply", default="")
    detected_intent = AliasProperty("recognized_intent", default="")

class ChatConversation(BaseModel):
    _table = "chat_conversations"
    _pk = "message_id"

# Models for 8 Core Agricultural Modules
class CropRecommendation(BaseModel):
    _table = "crop_recommendations"
    _pk = "rec_id"

class LandPlan(BaseModel):
    _table = "land_plans"
    _pk = "plan_id"

class CultivationSchedule(BaseModel):
    _table = "cultivation_schedules"
    _pk = "schedule_id"

class IrrigationLog(BaseModel):
    _table = "irrigation_logs"
    _pk = "log_id"

class MachineryInquiry(BaseModel):
    _table = "machinery_inquiries"
    _pk = "inquiry_id"

class LivestockRecord(BaseModel):
    _table = "livestock_records"
    _pk = "livestock_id"

class ProfitCalculation(BaseModel):
    _table = "profit_calculations"
    _pk = "calc_id"

class FarmerProfile(BaseModel):
    _table = "farmer_profiles"
    _pk = "profile_id"
    farmer_name = AliasProperty("full_name")
    land_size = AliasProperty("land_size_acres", default=4.5)
    water_availability = AliasProperty("water_source", default="")

class BenefitApplication(BaseModel):
    _table = "benefit_applications"
    _pk = "application_id"

class ApplicationDocument(BaseModel):
    _table = "application_documents"
    _pk = "doc_id"

class ApplicationStatusHistory(BaseModel):
    _table = "application_status_history"
    _pk = "history_id"

# ==============================================================================
# QUERY BUILDER & DATABASE SESSION
# ==============================================================================
class Query:
    def __init__(self, session, model_cls):
        self.session = session
        self.model_cls = model_cls
        self.filters = []
        self._order_by = None
        self._limit = None

    def filter(self, *expressions):
        for expr in expressions:
            self.filters.append(expr)
        return self

    def order_by(self, clause):
        self._order_by = clause
        return self

    def limit(self, n):
        self._limit = n
        return self

    def update(self, values_dict):
        # Update rows matching filters
        table = self.model_cls._table
        set_clauses = []
        params = []
        for k, v in values_dict.items():
            col_name = k.name if hasattr(k, "name") else str(k)
            set_clauses.append(f"{col_name} = ?")
            params.append(1 if v is True else (0 if v is False else v))

        sql = f"UPDATE {table} SET {', '.join(set_clauses)}"
        if self.filters:
            where_sql = []
            for f in self.filters:
                s, p = f.to_sql()
                where_sql.append(s)
                params.extend(p)
            sql += f" WHERE {' AND '.join(where_sql)}"

        cursor = self.session.conn.cursor()
        cursor.execute(sql, params)
        return cursor.rowcount

    def _execute(self):
        table = self.model_cls._table
        sql = f"SELECT * FROM {table}"
        params = []
        if self.filters:
            where_parts = []
            for f in self.filters:
                s, p = f.to_sql()
                where_parts.append(s)
                params.extend(p)
            sql += f" WHERE {' AND '.join(where_parts)}"

        if self._order_by:
            sql += f" ORDER BY {self._order_by}"

        if self._limit:
            sql += f" LIMIT {self._limit}"

        cursor = self.session.conn.cursor()
        cursor.execute(sql, params)
        rows = cursor.fetchall()

        results = []
        for row in rows:
            obj = self.model_cls(**dict(row))
            results.append(obj)
        return results

    def all(self):
        return self._execute()

    def first(self):
        self._limit = 1
        res = self._execute()
        return res[0] if res else None

class DatabaseSession:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, timeout=30.0)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.execute("PRAGMA journal_mode = WAL")
        self._pending_add = []
        self._pending_delete = []

    def query(self, model_cls):
        return Query(self, model_cls)

    def add(self, obj):
        self._pending_add.append(obj)

    def delete(self, obj):
        self._pending_delete.append(obj)

    def commit(self):
        cursor = self.conn.cursor()
        for obj in self._pending_delete:
            pk_name = obj._pk
            pk_val = getattr(obj, pk_name, None)
            if pk_val:
                cursor.execute(f"DELETE FROM {obj._table} WHERE {pk_name} = ?", [pk_val])
        self._pending_delete = []

        for obj in self._pending_add:
            pk_name = obj._pk
            pk_val = getattr(obj, pk_name, None)
            data = {}
            for k, v in obj.__dict__.items():
                if not k.startswith("_") and k != pk_name:
                    data[k] = 1 if v is True else (0 if v is False else (int(v) if hasattr(v, 'item') and isinstance(v.item(), int) else (float(v) if hasattr(v, 'item') and isinstance(v.item(), float) else v)))
                    
            cols = list(data.keys())
            if pk_val:
                set_clauses = [f"{c} = ?" for c in cols]
                vals = [data[c] for c in cols] + [pk_val]
                sql = f"UPDATE {obj._table} SET {', '.join(set_clauses)} WHERE {pk_name} = ?"
                cursor.execute(sql, vals)
            else:
                placeholders = ["?"] * len(cols)
                vals = [data[c] for c in cols]
                sql = f"INSERT INTO {obj._table} ({', '.join(cols)}) VALUES ({', '.join(placeholders)})"
                cursor.execute(sql, vals)
                setattr(obj, pk_name, cursor.lastrowid)

        self._pending_add = []
        self.conn.commit()

    def rollback(self):
        self._pending_add = []
        self._pending_delete = []
        self.conn.rollback()

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.rollback()
        else:
            self.commit()
        self.close()

def get_db():
    return DatabaseSession(Config.DATABASE_PATH)

def init_db():
    conn = sqlite3.connect(Config.DATABASE_PATH, timeout=30.0)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.execute("PRAGMA journal_mode = WAL")

    # 1. Farmers
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS farmers (
            farmer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            phone TEXT UNIQUE,
            password_hash TEXT,
            village TEXT NOT NULL,
            district TEXT NOT NULL,
            state TEXT DEFAULT 'Tamil Nadu',
            farm_area_acres REAL DEFAULT 4.5,
            soil_type TEXT DEFAULT 'Red Sandy Loam',
            main_crops TEXT DEFAULT 'Tomato, Paddy, Sugarcane',
            irrigation_source TEXT DEFAULT 'Borewell & Drip Irrigation',
            preferred_language TEXT DEFAULT 'en',
            role TEXT DEFAULT 'farmer',
            data_source TEXT DEFAULT 'real',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 2. Farms
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS farms (
            farm_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER NOT NULL,
            farm_name TEXT NOT NULL,
            location_coordinates TEXT,
            area_acres REAL NOT NULL,
            soil_ph REAL DEFAULT 7.2,
            data_source TEXT DEFAULT 'real',
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id) ON DELETE CASCADE
        )
    ''')

    # 3. Crop Damage Records
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS crop_damage_records (
            damage_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            farm_id INTEGER DEFAULT 1,
            crop_name TEXT NOT NULL,
            crop_variety TEXT DEFAULT 'Hybrid',
            crop_growth_stage TEXT,
            damage_type TEXT NOT NULL,
            affected_area_sqm REAL NOT NULL,
            total_farm_area_sqm REAL NOT NULL,
            damage_percentage REAL NOT NULL,
            observed_symptoms TEXT,
            weather_conditions TEXT,
            observation_date TEXT DEFAULT CURRENT_TIMESTAMP,
            previous_damage_status TEXT,
            image_reference TEXT,
            evidence_completeness REAL DEFAULT 0.85,
            estimated_loss_category TEXT,
            risk_level TEXT,
            action_advice TEXT,
            data_source TEXT DEFAULT 'real',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 4. Labourers & Requests
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS labourers (
            worker_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            village TEXT NOT NULL,
            district TEXT NOT NULL,
            worker_skill TEXT NOT NULL,
            expected_wage REAL NOT NULL,
            availability_status TEXT DEFAULT 'Available',
            rating REAL DEFAULT 4.8,
            data_source TEXT DEFAULT 'real',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS labour_requests (
            labour_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            agricultural_task TEXT NOT NULL,
            crop_name TEXT NOT NULL,
            required_workers INTEGER NOT NULL,
            available_workers INTEGER DEFAULT 0,
            task_start_date TEXT DEFAULT CURRENT_TIMESTAMP,
            task_deadline TEXT NOT NULL,
            working_hours REAL DEFAULT 8.0,
            offered_wage REAL NOT NULL,
            travel_distance_km REAL DEFAULT 4.5,
            allocation_status TEXT DEFAULT 'Pending',
            data_source TEXT DEFAULT 'real',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 5. Storage Batches
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS storage_batches (
            batch_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            crop_name TEXT NOT NULL,
            crop_variety TEXT DEFAULT 'Standard',
            harvest_date TEXT DEFAULT CURRENT_TIMESTAMP,
            storage_date TEXT DEFAULT CURRENT_TIMESTAMP,
            quantity_kg REAL NOT NULL,
            storage_type TEXT NOT NULL,
            temperature_c REAL NOT NULL,
            humidity_percentage REAL NOT NULL,
            storage_duration_days INTEGER DEFAULT 1,
            environmental_exposure REAL DEFAULT 0.0,
            observed_quality TEXT DEFAULT 'Fresh Market Condition',
            deterioration_level TEXT DEFAULT 'Low',
            spoilage_risk TEXT DEFAULT 'Low',
            estimated_remaining_storage_days INTEGER,
            iot_sensor_active INTEGER DEFAULT 0,
            data_source TEXT DEFAULT 'sensor',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 6. Inputs & Applications
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS input_products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            input_category TEXT NOT NULL,
            manufacturer TEXT NOT NULL,
            batch_number TEXT,
            manufacturing_date TEXT,
            expiry_date TEXT,
            recommended_dosage TEXT,
            active_ingredients TEXT,
            verification_status TEXT DEFAULT 'Verified',
            safety_warning TEXT,
            qr_code_data TEXT,
            data_source TEXT DEFAULT 'real'
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS input_applications (
            application_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            product_name TEXT NOT NULL,
            batch_number TEXT,
            crop_name TEXT NOT NULL,
            crop_growth_stage TEXT DEFAULT 'Vegetative',
            application_date TEXT NOT NULL,
            application_quantity REAL NOT NULL,
            application_unit TEXT NOT NULL,
            compatibility_status TEXT DEFAULT 'Compatible',
            safety_notes TEXT,
            safety_warning TEXT,
            data_source TEXT DEFAULT 'real',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 7. Agricultural Residues
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS agricultural_residues (
            residue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            crop_name TEXT NOT NULL,
            residue_type TEXT NOT NULL,
            quantity_kg REAL NOT NULL,
            residue_quantity_kg REAL DEFAULT 0.0,
            moisture_percentage REAL DEFAULT 18.0,
            location TEXT DEFAULT 'Pollachi',
            utilization_method TEXT,
            processing_cost REAL DEFAULT 0.0,
            transportation_cost REAL DEFAULT 0.0,
            estimated_output_quantity REAL DEFAULT 0.0,
            estimated_market_value REAL DEFAULT 0.0,
            environmental_score REAL DEFAULT 9.0,
            profitability_category TEXT,
            recommended_utilization TEXT,
            data_source TEXT DEFAULT 'real',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 8. Equipment & Maintenance
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS equipment (
            equipment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            equipment_type TEXT NOT NULL,
            equipment_model TEXT NOT NULL,
            equipment_age_years REAL DEFAULT 3.5,
            operating_hours REAL DEFAULT 850.0,
            last_maintenance_date TEXT,
            engine_condition TEXT DEFAULT 'Normal',
            vibration_level REAL DEFAULT 2.4,
            operating_temperature REAL DEFAULT 78.0,
            observed_symptoms TEXT,
            failure_risk TEXT DEFAULT 'Low Risk',
            failure_probability_label TEXT DEFAULT 'Low Risk',
            maintenance_priority TEXT DEFAULT 'Routine',
            estimated_repair_cost REAL DEFAULT 1200.0,
            maintenance_status TEXT DEFAULT 'Active',
            data_source TEXT DEFAULT 'sensor',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS maintenance_records (
            record_id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_id INTEGER,
            service_date TEXT NOT NULL,
            service_type TEXT NOT NULL,
            cost REAL NOT NULL,
            technician_notes TEXT,
            data_source TEXT DEFAULT 'real',
            FOREIGN KEY (equipment_id) REFERENCES equipment(equipment_id)
        )
    ''')

    # 9. Vehicles & Transportation
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vehicles (
            vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_name TEXT NOT NULL,
            vehicle_type TEXT NOT NULL,
            registration_number TEXT,
            capacity_kg REAL NOT NULL,
            refrigerated INTEGER DEFAULT 0,
            base_location TEXT NOT NULL,
            availability_status TEXT DEFAULT 'Available',
            data_source TEXT DEFAULT 'real'
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transportation_requests (
            transport_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            crop_name TEXT NOT NULL,
            produce_quantity_kg REAL NOT NULL,
            harvest_readiness_time TEXT DEFAULT CURRENT_TIMESTAMP,
            collection_location TEXT NOT NULL,
            destination_location TEXT NOT NULL,
            vehicle_type TEXT DEFAULT 'Pickup Truck',
            travel_distance_km REAL DEFAULT 35.0,
            estimated_travel_time TEXT,
            produce_perishability TEXT DEFAULT 'High',
            delivery_deadline TEXT DEFAULT CURRENT_TIMESTAMP,
            transportation_cost REAL DEFAULT 1200.0,
            quality_loss_estimate REAL DEFAULT 0.04,
            allocation_status TEXT DEFAULT 'Cooperative Matched',
            delivery_status TEXT DEFAULT 'Scheduled',
            data_source TEXT DEFAULT 'real',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 10. Water Quality
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS water_quality_readings (
            water_reading_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            farm_id INTEGER DEFAULT 1,
            water_source TEXT NOT NULL,
            crop_name TEXT DEFAULT 'Tomato',
            crop_growth_stage TEXT DEFAULT 'Vegetative Stage',
            water_ph REAL NOT NULL,
            electrical_conductivity REAL NOT NULL,
            temperature_c REAL DEFAULT 26.5,
            turbidity REAL DEFAULT 4.0,
            total_dissolved_solids REAL DEFAULT 520.0,
            sodium_level REAL DEFAULT 34.0,
            observation_date TEXT DEFAULT CURRENT_TIMESTAMP,
            water_quality_category TEXT DEFAULT 'Safe for Irrigation',
            crop_specific_risk TEXT DEFAULT 'Low Risk - Optimal for Solanaceous Crops',
            laboratory_verification_status TEXT DEFAULT 'Field Sensor Test',
            alert_generated INTEGER DEFAULT 0,
            data_source TEXT DEFAULT 'sensor',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 11. Notifications
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notifications (
            notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            module_source TEXT NOT NULL,
            category TEXT DEFAULT 'general',
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            severity TEXT DEFAULT 'info',
            is_read INTEGER DEFAULT 0,
            data_source TEXT DEFAULT 'real',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 12. Voice & Chat
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS voice_interactions (
            voice_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            spoken_text TEXT NOT NULL,
            recognized_intent TEXT,
            assistant_reply TEXT NOT NULL,
            audio_path TEXT,
            data_source TEXT DEFAULT 'real',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_conversations (
            message_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            session_id TEXT NOT NULL,
            sender TEXT NOT NULL,
            message_text TEXT NOT NULL,
            image_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 13. Schemes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS government_schemes (
            scheme_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            department TEXT NOT NULL,
            subsidy_details TEXT,
            eligibility TEXT NOT NULL,
            application_url TEXT NOT NULL,
            updated_date TEXT NOT NULL,
            data_source TEXT DEFAULT 'real'
        )
    ''')

    # 14. Core Agricultural Transformed Modules
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS crop_recommendations (
            rec_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            soil_n REAL,
            soil_p REAL,
            soil_k REAL,
            soil_ph REAL,
            soil_type TEXT,
            soil_moisture REAL,
            rainfall_mm REAL,
            temperature_c REAL,
            humidity REAL,
            state TEXT,
            district TEXT,
            season TEXT,
            top_recommended_crops TEXT,
            gemini_explanation TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS land_plans (
            plan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            plan_name TEXT,
            total_area REAL,
            area_unit TEXT,
            budget REAL,
            season TEXT,
            allocations_json TEXT,
            financial_summary_json TEXT,
            gemini_analysis TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cultivation_schedules (
            schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            crop_name TEXT,
            variety TEXT,
            sowing_date TEXT,
            area_acres REAL,
            stage_current TEXT,
            next_action TEXT,
            next_action_date TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS irrigation_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            crop_name TEXT,
            growth_stage TEXT,
            soil_type TEXT,
            soil_moisture REAL,
            field_area_acres REAL,
            irrigation_method TEXT,
            water_source TEXT,
            water_needed_litres REAL,
            duration_hours REAL,
            water_saved_litres REAL,
            status TEXT DEFAULT 'Completed',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS machinery_inquiries (
            inquiry_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            crop_name TEXT,
            land_area_acres REAL,
            soil_type TEXT,
            budget REAL,
            operation_type TEXT,
            recommended_machines TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS livestock_records (
            livestock_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            category TEXT,
            breed TEXT,
            quantity INTEGER,
            daily_feed_kg REAL,
            estimated_daily_cost REAL,
            estimated_monthly_income REAL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS profit_calculations (
            calc_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            crop_name TEXT,
            variety TEXT,
            quantity_kg REAL,
            market_name TEXT,
            modal_price_per_kg REAL,
            expected_revenue REAL,
            total_cost REAL,
            net_profit REAL,
            break_even_price REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 15. Centralized Farmer Profiles
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS farmer_profiles (
            profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER UNIQUE,
            full_name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            state TEXT DEFAULT 'Tamil Nadu',
            district TEXT DEFAULT 'Coimbatore',
            village TEXT DEFAULT 'Pollachi',
            land_size_acres REAL DEFAULT 4.5,
            ownership_type TEXT DEFAULT 'Owned',
            soil_type TEXT DEFAULT 'Red Sandy Loam',
            soil_condition TEXT DEFAULT 'Well-drained, fertile',
            soil_ph REAL DEFAULT 6.8,
            soil_n REAL DEFAULT 240.0,
            soil_p REAL DEFAULT 22.0,
            soil_k REAL DEFAULT 180.0,
            water_source TEXT DEFAULT 'Borewell & Farm Pond',
            irrigation_facilities TEXT DEFAULT 'Drip Irrigation',
            previous_crops TEXT DEFAULT 'Paddy, Groundnut',
            preferred_crops TEXT DEFAULT 'Tomato, Chilli, Paddy',
            farming_experience_years INTEGER DEFAULT 12,
            available_budget REAL DEFAULT 75000.0,
            available_machinery TEXT DEFAULT 'Mini Tractor, Rotavator, Knapsack Sprayer',
            livestock_details TEXT DEFAULT '2 Dairy Cows, 10 Country Chickens',
            farming_preferences TEXT DEFAULT 'Water-saving Micro-irrigation, Sustainable IPM',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 16. Government Benefit Applications
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS benefit_applications (
            application_id INTEGER PRIMARY KEY AUTOINCREMENT,
            reference_number TEXT UNIQUE NOT NULL,
            farmer_id INTEGER,
            scheme_type TEXT NOT NULL,
            scheme_name TEXT NOT NULL,
            applicant_name TEXT NOT NULL,
            phone TEXT,
            aadhaar_masked TEXT,
            state TEXT,
            district TEXT,
            village TEXT,
            land_size_acres REAL,
            ownership_type TEXT,
            crop_name TEXT,
            crop_variety TEXT,
            sowing_date TEXT,
            damage_date TEXT,
            damage_reason TEXT,
            damage_percentage REAL,
            affected_area_acres REAL,
            estimated_loss_inr REAL,
            bank_name TEXT,
            account_number_masked TEXT,
            ifsc_code TEXT,
            branch_name TEXT,
            kcc_loan_account TEXT,
            kcc_sanctioned_amount REAL,
            kcc_relief_requested TEXT,
            pmkisan_registration_no TEXT,
            status TEXT DEFAULT 'Draft',
            government_portal_url TEXT,
            official_application_number TEXT,
            official_remarks TEXT,
            documents_json TEXT,
            form_data_json TEXT,
            submission_date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 17. Application Uploaded Evidence & Documents
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS application_documents (
            doc_id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id INTEGER,
            farmer_id INTEGER,
            doc_type TEXT,
            original_name TEXT NOT NULL,
            file_path TEXT NOT NULL,
            file_size_kb REAL,
            mime_type TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (application_id) REFERENCES benefit_applications(application_id),
            FOREIGN KEY (farmer_id) REFERENCES farmers(farmer_id)
        )
    ''')

    # 18. Application Status Audit History
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS application_status_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id INTEGER,
            previous_status TEXT,
            new_status TEXT NOT NULL,
            notes TEXT,
            changed_by TEXT DEFAULT 'Farmer / System',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (application_id) REFERENCES benefit_applications(application_id)
        )
    ''')

    # Create upload directories
    upload_dir = os.path.join(os.path.dirname(__file__), "static", "uploads", "benefits")
    os.makedirs(upload_dir, exist_ok=True)

    conn.commit()
    conn.close()
    seed_demo_data()

def seed_demo_data():
    conn = sqlite3.connect(Config.DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM farmers")
    farmers_count = cursor.fetchone()[0]

    # Check and seed farmer profile for farmer 1
    cursor.execute("SELECT COUNT(*) FROM farmer_profiles")
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO farmer_profiles (
                farmer_id, full_name, phone, email, state, district, village,
                land_size_acres, ownership_type, soil_type, soil_condition, soil_ph,
                soil_n, soil_p, soil_k, water_source, irrigation_facilities,
                previous_crops, preferred_crops, farming_experience_years, available_budget,
                available_machinery, livestock_details, farming_preferences
            ) VALUES (
                1, 'Muthuvel Ramasamy', '9842100001', 'muthuvel@pollachi.tn.in', 'Tamil Nadu', 'Coimbatore', 'Pollachi North',
                4.5, 'Owned', 'Red Sandy Loam', 'Well-drained, moderately fertile', 6.8,
                240.0, 22.0, 180.0, 'Borewell & Farm Pond', 'Drip Irrigation',
                'Paddy, Groundnut', 'Tomato, Chilli, Paddy', 14, 85000.0,
                'Mini Tractor, Rotavator, Knapsack Sprayer, Drip Unit', '2 Dairy Cows (Kangayam), 12 Country Chickens',
                'Water-saving Drip, Biological IPM, Sustainable Soil Management'
            )
        ''')

    # Check and seed demo PMFBY application
    cursor.execute("SELECT COUNT(*) FROM benefit_applications")
    if cursor.fetchone()[0] == 0:
        import json
        demo_docs = json.dumps([
            {"name": "damage_field_proof.webp", "type": "photo", "url": "/static/images/irrigation_drip_field.webp"},
            {"name": "land_patta_7_12.pdf", "type": "document", "url": "#"}
        ])
        cursor.execute('''
            INSERT INTO benefit_applications (
                reference_number, farmer_id, scheme_type, scheme_name, applicant_name,
                phone, aadhaar_masked, state, district, village, land_size_acres,
                ownership_type, crop_name, crop_variety, damage_date, damage_reason, damage_percentage,
                affected_area_acres, estimated_loss_inr, bank_name, account_number_masked,
                ifsc_code, status, government_portal_url, official_remarks, documents_json,
                submission_date
            ) VALUES (
                'SF360-PMFBY-2026-4892', 1, 'pmfby', 'Pradhan Mantri Fasal Bima Yojana (PMFBY)',
                'Muthuvel Ramasamy', '9842100001', 'XXXX-XXXX-4912', 'Tamil Nadu', 'Coimbatore',
                'Pollachi North', 4.5, 'Owned', 'Tomato', 'Shivam F1', '2026-10-24', 'Unseasonal Heavy Rainfall & Waterlogging',
                45.0, 2.0, 54000.0, 'State Bank of India', 'XXXXXX3821', 'SBIN0001248',
                'Submitted', 'https://pmfby.gov.in', 'Under field verification by District Agricultural Insurance Surveyor.',
                ?, '2026-10-25 11:30:00'
            )
        ''', [demo_docs])

    if farmers_count > 0:
        conn.commit()
        conn.close()
        return

    from werkzeug.security import generate_password_hash
    pw = generate_password_hash("farmer123")
    cursor.execute('''
        INSERT INTO farmers (farmer_id, name, email, phone, password_hash, village, district, state, farm_area_acres, soil_type, main_crops, irrigation_source, role, preferred_language, data_source)
        VALUES (1, 'Muthuvel Ramasamy', 'muthuvel@pollachi.tn.in', '9842100001', ?, 'Pollachi North', 'Coimbatore', 'Tamil Nadu', 4.5, 'Red Sandy Loam', 'Tomato, Coconut, Paddy', 'Borewell & Canal Drip', 'farmer', 'en', 'real')
    ''', [pw])

    cursor.execute('''
        INSERT INTO farms (farm_id, farmer_id, farm_name, location_coordinates, area_acres, soil_ph, data_source)
        VALUES (1, 1, 'Muthuvel Ancestral Farm', '10.6580,77.0086', 4.5, 7.1, 'real')
    ''')

    cursor.execute('''
        INSERT INTO storage_batches (farmer_id, crop_name, crop_variety, quantity_kg, storage_type, temperature_c, humidity_percentage, storage_duration_days, environmental_exposure, observed_quality, deterioration_level, spoilage_risk, estimated_remaining_storage_days, data_source)
        VALUES (1, 'Tomato', 'Shivam F1 Hybrid', 1800.0, 'Dry Warehouse', 31.5, 84.0, 4, 38.4, 'Early Softening Observed', 'Moderate', 'Critical', 2, 'sensor')
    ''')

    cursor.execute('''
        INSERT INTO labourers (name, phone, village, district, worker_skill, expected_wage, availability_status, rating, data_source)
        VALUES 
        ('Kandasamy K', '9443100001', 'Anaimalai', 'Coimbatore', 'Harvesting & Grading', 450.0, 'Available', 4.9, 'real'),
        ('Muruganathan P', '9443100002', 'Kinathukadavu', 'Coimbatore', 'Transplanting & Spraying', 420.0, 'Available', 4.8, 'real'),
        ('Subramani V', '9443100003', 'Pollachi Rural', 'Coimbatore', 'General Harvesting', 400.0, 'Available', 4.7, 'real')
    ''')

    cursor.execute('''
        INSERT INTO vehicles (owner_name, vehicle_type, registration_number, capacity_kg, refrigerated, base_location, availability_status, data_source)
        VALUES 
        ('Selvam Transport', 'Tata Ace Mini Truck', 'TN-38-AX-4412', 1500.0, 0, 'Pollachi Hub', 'Available', 'real'),
        ('Marimuthu Logistics', 'Mahindra Bolero Maxi Truck', 'TN-41-V-8821', 2500.0, 0, 'Anaimalai Gate', 'Available', 'real')
    ''')

    cursor.execute('''
        INSERT INTO input_products (product_name, input_category, manufacturer, batch_number, manufacturing_date, expiry_date, recommended_dosage, active_ingredients, verification_status, safety_warning, data_source)
        VALUES 
        ('Copper Oxychloride 50 WP', 'Fungicide', 'Tata Rallis Ltd', 'COC-2025-A', '2025-01-10', '2027-06-30', '2.5g / Liter', 'Copper Oxychloride 50% WP', 'Verified', 'Wear nitrile gloves and face mask.', 'real'),
        ('Neem Seed Kernel Extract (NSKE 5%)', 'Bio-Pesticide', 'TNAU Bio-Agri', 'NSKE-TN-88', '2026-02-01', '2026-12-31', '50ml / Liter', 'Azadirachtin 0.15% EC', 'Verified', 'Safe for natural pollinators.', 'real')
    ''')

    cursor.execute('''
        INSERT INTO notifications (farmer_id, module_source, category, title, message, severity, is_read, data_source)
        VALUES 
        (1, 'storage', 'alert', 'Tomato Storage Spoilage Warning', 'Batch #1 temperature has reached 31.5C. Move produce to market within 2 days.', 'high', 0, 'real'),
        (1, 'labour', 'info', '3 Workers Matched for Tomorrow', 'Kandasamy and 2 others matched for tomato picking.', 'info', 0, 'real')
    ''')

    schemes = [
        ('PM-Kisan Samman Nidhi', 'Financial benefit of Rs. 6,000 per year in three equal installments to all eligible farmer families.', 'Department of Agriculture, Govt of India', 'Rs. 6,000 / year via direct bank transfer', 'All landholding farmer families', 'https://pmkisan.gov.in', '2026-01-15'),
        ('Pradhan Mantri Fasal Bima Yojana (PMFBY)', 'Comprehensive crop insurance coverage against non-preventable natural calamities from sowing to post-harvest.', 'Ministry of Agriculture', 'Low premium (1.5% - 2%) with financial claim settlement', 'All farmers growing notified crops', 'https://pmfby.gov.in', '2026-02-01'),
        ('Tamil Nadu Micro Irrigation Subsidy Scheme', '100% subsidy for small and marginal farmers for installing drip and sprinkler systems.', 'Tamil Nadu Horticultural Dept', '100% subsidy for small farmers (up to 5 acres)', 'Farmers with valid land and irrigation source', 'https://tnhorticulture.tn.gov.in', '2026-02-10')
    ]
    cursor.executemany('''
        INSERT INTO government_schemes (title, description, department, subsidy_details, eligibility, application_url, updated_date, data_source)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'real')
    ''', schemes)

    conn.commit()
    conn.close()

def get_or_create_farmer_profile(farmer_id=1):
    db = get_db()
    try:
        profile = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == farmer_id).first()
        if not profile:
            farmer = db.query(Farmer).filter(Farmer.farmer_id == farmer_id).first()
            name = farmer.name if farmer else "Muthuvel Ramasamy"
            phone = farmer.phone if farmer else "9842100001"
            email = farmer.email if farmer else "muthuvel@pollachi.tn.in"
            village = farmer.village if farmer else "Pollachi North"
            district = farmer.district if farmer else "Coimbatore"
            state = farmer.state if farmer else "Tamil Nadu"
            acres = farmer.farm_area_acres if farmer else 4.5
            soil = farmer.soil_type if farmer else "Red Sandy Loam"
            crops = farmer.main_crops if farmer else "Tomato, Coconut, Paddy"
            irr = farmer.irrigation_source if farmer else "Borewell & Canal Drip"

            profile = FarmerProfile(
                farmer_id=farmer_id,
                full_name=name,
                phone=phone,
                email=email,
                state=state,
                district=district,
                village=village,
                land_size_acres=acres,
                ownership_type="Owned",
                soil_type=soil,
                soil_condition="Well-drained, moderately fertile",
                soil_ph=6.8,
                soil_n=240.0,
                soil_p=22.0,
                soil_k=180.0,
                water_source=irr,
                irrigation_facilities="Drip Irrigation",
                previous_crops="Paddy, Groundnut",
                preferred_crops=crops,
                farming_experience_years=12,
                available_budget=75000.0,
                available_machinery="Mini Tractor, Rotavator, Knapsack Sprayer, Drip Unit",
                livestock_details="2 Dairy Cows (Kangayam), 12 Country Chickens",
                farming_preferences="Water-saving Micro-irrigation, Sustainable IPM"
            )
            db.add(profile)
            db.commit()
        return profile
    finally:
        db.close()

if __name__ == '__main__':
    init_db()
    print("SmartFarm 360 database initialized and seeded successfully.")
