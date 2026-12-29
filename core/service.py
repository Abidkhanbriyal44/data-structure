"""Abid Ali Mobile Shop — Mobile Shop Management System core service. SQLite, parameterised, transactional."""
import sqlite3, hashlib, os, re, csv, html, shutil, hmac
from datetime import date, timedelta, datetime

ROLES=("Admin","Manager","Salesman","Technician","Accountant")
PAYMENTS=("Cash","Bank Transfer","Card","EasyPaisa","JazzCash","Mixed")
def _hash(pw,salt=None):
    salt=salt or os.urandom(16).hex()
    return salt, hashlib.pbkdf2_hmac('sha256',pw.encode(),bytes.fromhex(salt),120000).hex()
def today(): return date.today().isoformat()
def _pos_int(v,label="Quantity"):
    if isinstance(v,bool) or int(v)!=v or int(v)<=0: raise ValueError(f"{label} must be a positive whole number")
    return int(v)
def _nonneg(v,label="Amount"):
    if v is None or float(v)<0: raise ValueError(f"{label} cannot be negative")
    return float(v)

class Shop:
    def __init__(self,db="mobile_shop.db"):
        self.db=db; self.conn=sqlite3.connect(db); self.conn.row_factory=sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON"); self._schema(); self.user=None
    def _schema(self):
        c=self.conn
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT,username TEXT UNIQUE,salt TEXT,pw TEXT,phone TEXT,role TEXT,active INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,ts TEXT,user TEXT,action TEXT,detail TEXT);
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);
        CREATE TABLE IF NOT EXISTS suppliers(id INTEGER PRIMARY KEY,name TEXT,company TEXT,phone TEXT,address TEXT,city TEXT,balance REAL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY,name TEXT,phone TEXT UNIQUE,cnic TEXT,address TEXT,city TEXT,notes TEXT);
        CREATE TABLE IF NOT EXISTS phones(id INTEGER PRIMARY KEY,brand TEXT,model TEXT,variant TEXT,colour TEXT,condition TEXT,imei1 TEXT UNIQUE,imei2 TEXT UNIQUE,purchase_price REAL,sale_price REAL,supplier_id INTEGER,status TEXT DEFAULT 'In Stock',warranty_type TEXT,warranty_start TEXT,warranty_expiry TEXT,created TEXT);
        CREATE TABLE IF NOT EXISTS accessories(id INTEGER PRIMARY KEY,name TEXT,category TEXT,brand TEXT,compatible TEXT,qty INTEGER,purchase_price REAL,sale_price REAL);
        CREATE TABLE IF NOT EXISTS purchases(id INTEGER PRIMARY KEY,supplier_id INTEGER,date TEXT,total REAL,paid REAL,discount REAL);
        CREATE TABLE IF NOT EXISTS sales(id INTEGER PRIMARY KEY,invoice TEXT UNIQUE,date TEXT,customer_id INTEGER,salesman TEXT,total REAL,cost REAL,discount REAL,tax REAL,payment TEXT,status TEXT DEFAULT 'Completed');
        CREATE TABLE IF NOT EXISTS sale_items(id INTEGER PRIMARY KEY,sale_id INTEGER,kind TEXT,ref_id INTEGER,name TEXT,qty INTEGER,price REAL,cost REAL);
        CREATE TABLE IF NOT EXISTS held_bills(id INTEGER PRIMARY KEY,date TEXT,data TEXT);
        CREATE TABLE IF NOT EXISTS repairs(id INTEGER PRIMARY KEY,job TEXT UNIQUE,customer_id INTEGER,brand TEXT,model TEXT,imei TEXT,fault TEXT,accessories TEXT,estimate REAL,advance REAL,promised TEXT,status TEXT DEFAULT 'Received',technician TEXT,final_cost REAL,paid REAL,warranty_days INTEGER,created TEXT);
        CREATE TABLE IF NOT EXISTS repair_parts(id INTEGER PRIMARY KEY,repair_id INTEGER,accessory_id INTEGER,qty INTEGER);
        CREATE TABLE IF NOT EXISTS warranty_claims(id INTEGER PRIMARY KEY,phone_id INTEGER,fault TEXT,date TEXT,handling TEXT,resolution TEXT,status TEXT DEFAULT 'Pending');
        CREATE TABLE IF NOT EXISTS installments(id INTEGER PRIMARY KEY,phone_id INTEGER,customer_id INTEGER,total REAL,advance REAL,n INTEGER,amount REAL,created TEXT,status TEXT DEFAULT 'Active');
        CREATE TABLE IF NOT EXISTS installment_schedule(id INTEGER PRIMARY KEY,plan_id INTEGER,due TEXT,amount REAL,paid REAL DEFAULT 0,status TEXT DEFAULT 'Pending');
        CREATE TABLE IF NOT EXISTS installment_payments(id INTEGER PRIMARY KEY,plan_id INTEGER,date TEXT,amount REAL,method TEXT,receiver TEXT);
        CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY,date TEXT,category TEXT,amount REAL,paid_to TEXT,notes TEXT);
        CREATE TABLE IF NOT EXISTS stock_history(id INTEGER PRIMARY KEY,imei TEXT,date TEXT,user TEXT,reason TEXT);
        CREATE TABLE IF NOT EXISTS price_history(id INTEGER PRIMARY KEY,phone_id INTEGER,old REAL,new REAL,date TEXT);
        """)
        defaults={"shop_name":"Abid Ali Mobile Shop","owner_name":"Abid Ali","address":"Layyah, Pakistan","phone":"","footer":"Thank you for shopping with us.","low_stock":"2","return_days":"7","warranty_days":"365","tax_rate":"0","currency":"PKR","late_fee":"0"}
        for k,v in defaults.items(): c.execute("INSERT OR IGNORE INTO settings VALUES(?,?)",(k,v))
        c.commit()
    def audit(self,action,detail=""):
        self.conn.execute("INSERT INTO audit(ts,user,action,detail) VALUES(?,?,?,?)",(datetime.now().isoformat(timespec='seconds'),self.user['username'] if self.user else 'system',action,str(detail)[:500]))
    def setting(self,k): 
        r=self.conn.execute("SELECT value FROM settings WHERE key=?",(k,)).fetchone(); return r[0] if r else ""
    def set_setting(self,k,v):
        self.require("Admin")
        numeric={"tax_rate":(0,100),"warranty_days":(0,3650),"return_days":(0,365),"low_stock":(0,100000),"late_fee":(0,1000000)}
        if k in numeric:
            try: fv=float(v)
            except (TypeError,ValueError): raise ValueError(f"{k} must be a number")
            lo,hi=numeric[k]
            if not lo<=fv<=hi: raise ValueError(f"{k} must be between {lo} and {hi}")
        self.conn.execute("INSERT OR REPLACE INTO settings VALUES(?,?)",(k,str(v))); self.audit("settings",k); self.conn.commit()
    # users
    def has_users(self): return self.conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]>0
    def create_first_admin(self,name,username,password):
        if self.has_users(): raise ValueError("Admin already exists")
        return self._create_user(name,username,password,"","Admin")
    def _create_user(self,name,username,password,phone,role):
        if role not in ROLES: raise ValueError("Invalid role")
        if not name.strip() or not username.strip(): raise ValueError("Name and username required")
        if len(password)<6: raise ValueError("Password must be at least 6 characters")
        if self.conn.execute("SELECT 1 FROM users WHERE LOWER(username)=LOWER(?)",(username.strip(),)).fetchone(): raise ValueError("Username already exists")
        salt,pw=_hash(password)
        try: cur=self.conn.execute("INSERT INTO users(name,username,salt,pw,phone,role) VALUES(?,?,?,?,?,?)",(name.strip(),username.strip(),salt,pw,phone,role))
        except sqlite3.IntegrityError: raise ValueError("Username already exists")
        self.audit("create_user",username); self.conn.commit(); return cur.lastrowid
    def create_user(self,*a):
        self.require("Admin"); return self._create_user(*a)
    def login(self,username,password):
        r=self.conn.execute("SELECT * FROM users WHERE LOWER(username)=LOWER(?)",(username.strip(),)).fetchone()
        if not r or not r["active"]: raise ValueError("Invalid username or password")
        _,pw=_hash(password,r["salt"])
        if not hmac.compare_digest(pw,r["pw"]): raise ValueError("Invalid username or password")
        self.user=dict(r); self.audit("login",username); self.conn.commit(); return self.user
    def logout(self):
        if self.user: self.audit("logout",self.user['username']); self.conn.commit()
        self.user=None
    def require(self,*roles):
        if getattr(self,"_seeding",False): return
        if not self.user: raise PermissionError("Login required")
        r=self.conn.execute("SELECT active,role FROM users WHERE id=?",(self.user["id"],)).fetchone()
        if not r or not r[0]: self.user=None; raise PermissionError("Session ended: account deactivated or removed")
        self.user["role"]=r[1]
        if roles and self.user["role"] not in roles and self.user["role"]!="Admin": raise PermissionError(f"Requires {'/'.join(roles)}")
    def set_user_active(self,uid,active):
        self.require("Admin")
        r=self.conn.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone()
        if not r: raise ValueError("User not found")
        if not active and self.user and uid==self.user["id"]: raise ValueError("You cannot deactivate your own account")
        if not active and r["role"]=="Admin" and self.conn.execute("SELECT COUNT(*) FROM users WHERE role='Admin' AND active=1").fetchone()[0]<=1:
            raise ValueError("Cannot deactivate the last active Admin")
        self.conn.execute("UPDATE users SET active=? WHERE id=?",(1 if active else 0,uid)); self.audit("user_active",uid); self.conn.commit()
    def reset_password(self,uid,password):
        self.require("Admin")
        if len(password)<6: raise ValueError("Password must be at least 6 characters")
        if not self.conn.execute("SELECT 1 FROM users WHERE id=?",(uid,)).fetchone(): raise ValueError("User not found")
        salt,pw=_hash(password); self.conn.execute("UPDATE users SET salt=?,pw=? WHERE id=?",(salt,pw,uid)); self.audit("reset_password",uid); self.conn.commit()
    def users(self):
        self.require(); return [dict(r) for r in self.conn.execute("SELECT id,name,username,phone,role,active FROM users ORDER BY id")]
    # master data
    def add_supplier(self,name,company="",phone="",address="",city=""):
        self.require("Admin","Manager","Accountant")
        if not name.strip(): raise ValueError("Supplier name required")
        cur=self.conn.execute("INSERT INTO suppliers(name,company,phone,address,city) VALUES(?,?,?,?,?)",(name.strip(),company,phone.strip(),address,city)); self.conn.commit(); return cur.lastrowid
    def add_customer(self,name,phone,cnic="",address="",city="",notes=""):
        self.require("Admin","Manager","Salesman")
        if not name.strip() or not phone.strip(): raise ValueError("Customer name and phone required")
        try: cur=self.conn.execute("INSERT INTO customers(name,phone,cnic,address,city,notes) VALUES(?,?,?,?,?,?)",(name.strip(),phone.strip(),cnic,address,city,notes))
        except sqlite3.IntegrityError: raise ValueError("Customer phone already exists")
        self.conn.commit(); return cur.lastrowid
    def add_phone(self,brand,model,variant,colour,condition,imei1,imei2,purchase,sale,supplier_id=None,_commit=True):
        self.require("Admin","Manager")
        imei1=(imei1 or "").strip(); imei2=(imei2 or "").strip()
        if not brand.strip() or not model.strip(): raise ValueError("Brand and model required")
        if not re.fullmatch(r"\d{15}",imei1): raise ValueError(f"Invalid IMEI-1 format: {imei1 or '(empty)'} (15 digits required)")
        if imei2 and not re.fullmatch(r"\d{15}",imei2): raise ValueError(f"Invalid IMEI-2 format: {imei2} (15 digits required)")
        if imei2 and imei2==imei1: raise ValueError("IMEI-1 and IMEI-2 cannot be the same")
        for imei in (imei1,imei2):
            if imei and self.conn.execute("SELECT 1 FROM phones WHERE imei1=? OR imei2=?",(imei,imei)).fetchone():
                raise ValueError(f"Duplicate IMEI: {imei} already exists in inventory")
        _nonneg(purchase,"Purchase price"); _nonneg(sale,"Sale price")
        if supplier_id is not None and not self.conn.execute("SELECT 1 FROM suppliers WHERE id=?",(supplier_id,)).fetchone():
            raise ValueError("Supplier not found")
        try: cur=self.conn.execute("INSERT INTO phones(brand,model,variant,colour,condition,imei1,imei2,purchase_price,sale_price,supplier_id,created) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (brand.strip(),model.strip(),variant,colour,condition,imei1,imei2 or None,purchase,sale,supplier_id,today()))
        except sqlite3.IntegrityError: raise ValueError("Duplicate IMEI")
        self.conn.execute("INSERT INTO stock_history(imei,date,user,reason) VALUES(?,?,?,?)",(imei1,today(),self.user['username'] if self.user else 'system','Stock in'))
        self.audit("add_phone",imei1)
        if _commit: self.conn.commit()
        return cur.lastrowid
    def add_accessory(self,name,category,brand,compatible,qty,purchase,sale):
        self.require("Admin","Manager")
        if not name.strip(): raise ValueError("Accessory name required")
        if isinstance(qty,bool) or int(qty)!=qty or qty<0: raise ValueError("Quantity must be a whole number, zero or more")
        _nonneg(purchase,"Purchase price"); _nonneg(sale,"Sale price")
        cur=self.conn.execute("INSERT INTO accessories(name,category,brand,compatible,qty,purchase_price,sale_price) VALUES(?,?,?,?,?,?,?)",(name,category,brand,compatible,qty,purchase,sale)); self.conn.commit(); return cur.lastrowid
    def purchase(self,supplier_id,items,discount=0,paid=0):
        """items: [('phone',dict...),('accessory',(id,qty,cost))] — validated first, then one transaction."""
        self.require("Admin","Manager","Accountant")
        if not items: raise ValueError("Purchase has no items")
        if not self.conn.execute("SELECT 1 FROM suppliers WHERE id=?",(supplier_id,)).fetchone(): raise ValueError("Supplier not found")
        _nonneg(discount,"Discount"); _nonneg(paid,"Paid amount")
        subtotal=0; seen_imei=set()
        for kind,item in items:
            if kind=='phone':
                _nonneg(item['purchase_price'],"Purchase price"); _nonneg(item['sale_price'],"Sale price")
                for imei in (str(item.get('imei1','')).strip(),str(item.get('imei2','') or '').strip()):
                    if imei:
                        if imei in seen_imei: raise ValueError(f"Duplicate IMEI in this purchase: {imei}")
                        seen_imei.add(imei)
                subtotal+=item['purchase_price']
            elif kind=='accessory':
                aid,qty,cost=item; _pos_int(qty); _nonneg(cost,"Cost")
                if not self.conn.execute("SELECT 1 FROM accessories WHERE id=?",(aid,)).fetchone(): raise ValueError("Accessory not found")
                subtotal+=qty*cost
            else: raise ValueError(f"Invalid purchase item kind: {kind}")
        if discount>subtotal: raise ValueError("Discount cannot exceed purchase total")
        total=subtotal-discount
        if paid>total: raise ValueError("Paid amount cannot exceed purchase total")
        with self.conn:
            cur=self.conn.execute("INSERT INTO purchases(supplier_id,date,total,paid,discount) VALUES(?,?,?,?,?)",(supplier_id,today(),total,paid,discount)); pid=cur.lastrowid
            for kind,item in items:
                if kind=='phone':
                    self.add_phone(item['brand'],item['model'],item.get('variant',''),item.get('colour',''),item.get('condition','New'),item['imei1'],item.get('imei2',''),item['purchase_price'],item['sale_price'],supplier_id,_commit=False)
                else:
                    aid,qty,cost=item
                    self.conn.execute("UPDATE accessories SET qty=qty+? WHERE id=?",(qty,aid))
            self.conn.execute("UPDATE suppliers SET balance=balance+? WHERE id=?",(total-paid,supplier_id))
            self.audit("purchase",pid)
        return pid
    def pay_supplier(self,sid,amount):
        self.require("Admin","Manager","Accountant")
        if amount<=0: raise ValueError("Amount must be positive")
        r=self.conn.execute("SELECT balance FROM suppliers WHERE id=?",(sid,)).fetchone()
        if not r: raise ValueError("Supplier not found")
        if amount>r[0]+0.01: raise ValueError(f"Payment exceeds payable balance PKR {r[0]:,.0f}")
        self.conn.execute("UPDATE suppliers SET balance=balance-? WHERE id=?",(amount,sid)); self.audit("pay_supplier",sid); self.conn.commit()
    # POS
    def sell(self,customer_id,items,payment="Cash",discount=0,warranty_type="Company"):
        """items [('phone',id),('accessory',id,qty)] transactional, double-sale proof"""
        self.require("Admin","Manager","Salesman")
        if payment not in PAYMENTS: raise ValueError("Invalid payment method")
        if not items: raise ValueError("Bill is empty")
        _nonneg(discount,"Discount")
        if not self.conn.execute("SELECT 1 FROM customers WHERE id=?",(customer_id,)).fetchone(): raise ValueError("Customer not found")
        phone_ids=[i[1] for i in items if i[0]=='phone']
        if len(phone_ids)!=len(set(phone_ids)): raise ValueError("Same phone added twice in one bill")
        for i in items:
            if i[0] not in ('phone','accessory'): raise ValueError(f"Invalid bill item: {i[0]}")
            if i[0]=='accessory': _pos_int(i[2])
        total=cost=0; lines=[]
        with self.conn:
            for item in items:
                if item[0]=='phone':
                    r=self.conn.execute("SELECT * FROM phones WHERE id=?",(item[1],)).fetchone()
                    if not r: raise ValueError("Phone not found")
                    if r["status"]!="In Stock": raise ValueError(f"Phone {r['imei1']} is not In Stock ({r['status']})")
                    cur=self.conn.execute("UPDATE phones SET status='Sold',warranty_type=?,warranty_start=?,warranty_expiry=? WHERE id=? AND status='In Stock'",
                        (warranty_type,today(),(date.today()+timedelta(days=int(self.setting('warranty_days')))).isoformat(),item[1]))
                    if cur.rowcount!=1: raise ValueError("Phone already sold")
                    total+=r["sale_price"]; cost+=r["purchase_price"]; lines.append(('phone',r["id"],f"{r['brand']} {r['model']} IMEI {r['imei1']}",1,r["sale_price"],r["purchase_price"]))
                else:
                    aid,qty=item[1],item[2]
                    r=self.conn.execute("SELECT * FROM accessories WHERE id=?",(aid,)).fetchone()
                    if not r or r["qty"]<qty: raise ValueError("Accessory out of stock")
                    self.conn.execute("UPDATE accessories SET qty=qty-? WHERE id=? AND qty>=?",(qty,aid,qty))
                    total+=qty*r["sale_price"]; cost+=qty*r["purchase_price"]; lines.append(('accessory',aid,r["name"],qty,r["sale_price"],r["purchase_price"]))
            if discount>total: raise ValueError("Discount cannot exceed bill total")
            tax=round((total-discount)*float(self.setting('tax_rate') or 0)/100,2)
            grand=round(total-discount+tax,2)
            inv=f"INV-{1000+self.conn.execute('SELECT COUNT(*) FROM sales').fetchone()[0]+1}"
            cur=self.conn.execute("INSERT INTO sales(invoice,date,customer_id,salesman,total,cost,discount,tax,payment) VALUES(?,?,?,?,?,?,?,?,?)",
                (inv,today(),customer_id,self.user['name'] if self.user else 'Demo',grand,cost,discount,tax,payment)); sid=cur.lastrowid
            for l in lines: self.conn.execute("INSERT INTO sale_items(sale_id,kind,ref_id,name,qty,price,cost) VALUES(?,?,?,?,?,?,?)",(sid,)+l)
            self.audit("sale",inv)
        return {"invoice":inv,"total":grand,"id":sid}
    def return_sale(self,sale_id):
        self.require("Admin","Manager")
        r=self.conn.execute("SELECT * FROM sales WHERE id=?",(sale_id,)).fetchone()
        if not r or r["status"]!="Completed": raise ValueError("Sale cannot be returned")
        if (date.today()-date.fromisoformat(r["date"])).days>int(self.setting('return_days')): raise ValueError("Return period expired")
        with self.conn:
            for it in self.conn.execute("SELECT * FROM sale_items WHERE sale_id=?",(sale_id,)):
                if it["kind"]=='phone': self.conn.execute("UPDATE phones SET status='In Stock',warranty_type=NULL,warranty_start=NULL,warranty_expiry=NULL WHERE id=?",(it["ref_id"],))
                else: self.conn.execute("UPDATE accessories SET qty=qty+? WHERE id=?",(it["qty"],it["ref_id"]))
            self.conn.execute("UPDATE sales SET status='Returned' WHERE id=?",(sale_id,))
    def hold_bill(self,data):
        self.require("Admin","Manager","Salesman")
        if not data or not str(data).strip() or str(data).strip()=="[]": raise ValueError("Nothing to hold: bill is empty")
        cur=self.conn.execute("INSERT INTO held_bills(date,data) VALUES(?,?)",(today(),data)); self.conn.commit(); return cur.lastrowid
    # repairs / warranty
    def create_repair(self,customer_id,brand,model,imei,fault,accessories,estimate,advance,promised,technician=""):
        self.require("Admin","Manager","Technician","Salesman")
        if not self.conn.execute("SELECT 1 FROM customers WHERE id=?",(customer_id,)).fetchone(): raise ValueError("Customer not found")
        if not brand.strip() or not model.strip() or not fault.strip(): raise ValueError("Brand, model and fault required")
        _nonneg(estimate,"Estimate"); _nonneg(advance,"Advance")
        if advance>estimate: raise ValueError("Advance cannot exceed estimate")
        if promised:
            try: date.fromisoformat(str(promised))
            except ValueError: raise ValueError("Promised date must be YYYY-MM-DD")
        job=f"JOB-{1000+self.conn.execute('SELECT COUNT(*) FROM repairs').fetchone()[0]+1}"
        cur=self.conn.execute("INSERT INTO repairs(job,customer_id,brand,model,imei,fault,accessories,estimate,advance,promised,technician,created) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (job,customer_id,brand,model,imei,fault,accessories,estimate,advance,promised,technician,today())); self.conn.commit(); return job,cur.lastrowid
    _REPAIR_RANK={"Received":0,"In Diagnosis":1,"Waiting for Part":2,"In Repair":3,"Ready":4,"Delivered":5}
    def repair_status(self,rid,status,final_cost=None,paid=None,warranty_days=30):
        self.require("Admin","Manager","Technician")
        if status not in tuple(self._REPAIR_RANK)+("Cancelled",): raise ValueError("Invalid repair status")
        r=self.conn.execute("SELECT * FROM repairs WHERE id=?",(rid,)).fetchone()
        if not r: raise ValueError("Repair job not found")
        cur=r["status"]
        if cur in ("Delivered","Cancelled") and status!=cur:
            raise ValueError(f"Repair is {cur} and cannot move back to {status}")
        if status!="Cancelled" and cur!="Cancelled" and self._REPAIR_RANK[status]<self._REPAIR_RANK[cur] \
           and not (cur=="In Repair" and status=="Waiting for Part"):
            raise ValueError(f"Repair cannot move backwards from {cur} to {status}")
        if final_cost is not None: _nonneg(final_cost,"Final cost")
        if paid is not None: _nonneg(paid,"Paid amount")
        eff_final=final_cost if final_cost is not None else r["final_cost"]
        eff_paid=paid if paid is not None else r["paid"]
        if eff_final is not None and eff_paid is not None and eff_paid>eff_final+0.01:
            raise ValueError("Paid amount cannot exceed final cost")
        self.conn.execute("UPDATE repairs SET status=?,final_cost=COALESCE(?,final_cost),paid=COALESCE(?,paid),warranty_days=? WHERE id=?",(status,final_cost,paid,warranty_days,rid))
        self.audit("repair_status",f"{rid}:{cur}->{status}"); self.conn.commit()
    def repair_part(self,rid,aid,qty):
        self.require("Admin","Manager","Technician")
        _pos_int(qty)
        job=self.conn.execute("SELECT status FROM repairs WHERE id=?",(rid,)).fetchone()
        if not job: raise ValueError("Repair job not found")
        if job[0] in ("Delivered","Cancelled"): raise ValueError(f"Cannot add parts to a {job[0]} repair")
        r=self.conn.execute("SELECT qty FROM accessories WHERE id=?",(aid,)).fetchone()
        if not r or r[0]<qty: raise ValueError("Part out of stock")
        with self.conn:
            cur=self.conn.execute("UPDATE accessories SET qty=qty-? WHERE id=? AND qty>=?",(qty,aid,qty))
            if cur.rowcount!=1: raise ValueError("Part out of stock")
            self.conn.execute("INSERT INTO repair_parts(repair_id,accessory_id,qty) VALUES(?,?,?)",(rid,aid,qty))
    def warranty_check(self,imei):
        self.require()
        r=self.conn.execute("SELECT * FROM phones WHERE imei1=? OR imei2=?",(imei,imei)).fetchone()
        if not r: raise ValueError("IMEI not found")
        exp=r["warranty_expiry"]; remaining=(date.fromisoformat(exp)-date.today()).days if exp else None
        return {"phone":dict(r),"remaining_days":remaining,"active":bool(remaining is not None and remaining>=0)}
    def warranty_claim(self,imei,fault,handling="Company"):
        self.require("Admin","Manager","Technician","Salesman")
        w=self.warranty_check(imei)
        if w["phone"]["status"] not in ("Sold","Sold-Installment"): raise ValueError("Phone was not sold from this shop; no warranty claim")
        if not w["active"]: raise ValueError("Warranty has expired or was never activated")
        if self.conn.execute("SELECT 1 FROM warranty_claims WHERE phone_id=? AND status='Pending'",(w["phone"]["id"],)).fetchone():
            raise ValueError("A pending warranty claim already exists for this phone")
        cur=self.conn.execute("INSERT INTO warranty_claims(phone_id,fault,date,handling) VALUES(?,?,?,?)",(w["phone"]["id"],fault,today(),handling)); self.conn.commit(); return cur.lastrowid
    # installments
    def create_installment(self,phone_id,customer_id,total,advance,n):
        self.require("Admin","Manager","Accountant")
        if not self.conn.execute("SELECT 1 FROM customers WHERE id=?",(customer_id,)).fetchone(): raise ValueError("Customer not found")
        _pos_int(n,"Number of installments")
        if n>60: raise ValueError("Installments cannot exceed 60")
        if total<=0 or advance<0 or advance>=total: raise ValueError("Invalid installment plan")
        amount=round((total-advance)/n,2)
        last=round(total-advance-amount*(n-1),2)
        if amount<=0 or last<=0: raise ValueError("Installment amount too small for this many installments")
        with self.conn:
            cur=self.conn.execute("UPDATE phones SET status='Sold-Installment' WHERE id=? AND status='In Stock'",(phone_id,))
            if cur.rowcount!=1: raise ValueError("Phone not available for installments")
            cur=self.conn.execute("INSERT INTO installments(phone_id,customer_id,total,advance,n,amount,created) VALUES(?,?,?,?,?,?,?)",(phone_id,customer_id,total,advance,n,amount,today())); pid=cur.lastrowid
            for i in range(1,n+1):
                due=(date.today()+timedelta(days=30*i)).isoformat()
                amt=amount if i<n else round(total-advance-amount*(n-1),2)
                self.conn.execute("INSERT INTO installment_schedule(plan_id,due,amount) VALUES(?,?,?)",(pid,due,amt))
        return pid
    def pay_installment(self,plan_id,amount,method="Cash"):
        self.require("Admin","Manager","Salesman","Accountant")
        if method not in PAYMENTS: raise ValueError("Invalid payment method")
        if amount<=0: raise ValueError("Amount must be positive")
        plan=self.conn.execute("SELECT status FROM installments WHERE id=?",(plan_id,)).fetchone()
        if not plan: raise ValueError("Installment plan not found")
        if plan[0]=="Completed": raise ValueError("Installment plan is already fully paid")
        remaining=self.installment_balance(plan_id)
        if amount>remaining+0.01: raise ValueError(f"Overpayment: remaining balance is PKR {remaining:,.0f}")
        with self.conn:
            left=amount
            for s in self.conn.execute("SELECT * FROM installment_schedule WHERE plan_id=? AND status!='Paid' ORDER BY due",(plan_id,)).fetchall():
                if left<=0: break
                pay=min(left,s["amount"]-s["paid"]); left-=pay
                newpaid=s["paid"]+pay
                self.conn.execute("UPDATE installment_schedule SET paid=?,status=? WHERE id=?",(newpaid,'Paid' if newpaid>=s["amount"]-0.01 else 'Partial',s["id"]))
            self.conn.execute("INSERT INTO installment_payments(plan_id,date,amount,method,receiver) VALUES(?,?,?,?,?)",(plan_id,today(),amount,method,self.user['name'] if self.user else 'Demo'))
            if self.installment_balance(plan_id)<=0.01: self.conn.execute("UPDATE installments SET status='Completed' WHERE id=?",(plan_id,))
        return self.installment_balance(plan_id)
    def installment_balance(self,plan_id):
        r=self.conn.execute("SELECT COALESCE(SUM(amount-paid),0) FROM installment_schedule WHERE plan_id=?",(plan_id,)).fetchone(); return round(r[0],2)
    # expenses/reports/search
    def add_expense(self,category,amount,paid_to="",notes=""):
        self.require("Admin","Manager","Accountant")
        if not category.strip(): raise ValueError("Expense category required")
        if amount<=0: raise ValueError("Amount must be positive")
        cur=self.conn.execute("INSERT INTO expenses(date,category,amount,paid_to,notes) VALUES(?,?,?,?,?)",(today(),category,amount,paid_to,notes)); self.conn.commit(); return cur.lastrowid
    def dashboard(self):
        self.require()
        q=lambda s,p=(): self.conn.execute(s,p).fetchone()[0] or 0
        return {"today_sales":q("SELECT SUM(total) FROM sales WHERE date=? AND status='Completed'",(today(),)),
        "today_profit":q("SELECT SUM(total-cost) FROM sales WHERE date=? AND status='Completed'",(today(),)),
        "phones_in_stock":q("SELECT COUNT(*) FROM phones WHERE status='In Stock'"),
        "pending_repairs":q("SELECT COUNT(*) FROM repairs WHERE status NOT IN ('Delivered','Cancelled')"),
        "overdue_installments":q("SELECT COUNT(*) FROM installment_schedule WHERE due<? AND status!='Paid'",(today(),)),
        "low_stock":q("SELECT COUNT(*) FROM accessories WHERE qty<=?",(int(self.setting('low_stock')),)),
        "warranty_expiring":q("SELECT COUNT(*) FROM phones WHERE warranty_expiry BETWEEN ? AND ?",(today(),(date.today()+timedelta(days=30)).isoformat()))}
    def report_pl(self):
        self.require("Admin","Manager","Accountant")
        q=lambda s: self.conn.execute(s).fetchone()[0] or 0
        sales=q("SELECT SUM(total-cost) FROM sales WHERE status='Completed'"); repairs=q("SELECT SUM(COALESCE(final_cost,0)) FROM repairs WHERE status='Delivered'")
        inst=q("SELECT SUM(amount) FROM installment_payments"); exp=q("SELECT SUM(amount) FROM expenses")
        return {"sales_profit":sales,"repair_income":repairs,"installment_collected":inst,"expenses":exp,"net":sales+repairs-exp}
    def search(self,term):
        self.require()
        esc=str(term).replace("\\","\\\\").replace("%","\\%").replace("_","\\_")
        like=f"%{esc}%"
        out={}
        out['phones']=[dict(r) for r in self.conn.execute("SELECT * FROM phones WHERE imei1 LIKE ? ESCAPE '\\' OR brand LIKE ? ESCAPE '\\' OR model LIKE ? ESCAPE '\\'",(like,like,like))]
        out['customers']=[dict(r) for r in self.conn.execute("SELECT * FROM customers WHERE name LIKE ? ESCAPE '\\' OR phone LIKE ? ESCAPE '\\' OR cnic LIKE ? ESCAPE '\\'",(like,like,like))]
        out['suppliers']=[dict(r) for r in self.conn.execute("SELECT * FROM suppliers WHERE name LIKE ? ESCAPE '\\' OR phone LIKE ? ESCAPE '\\'",(like,like))]
        out['repairs']=[dict(r) for r in self.conn.execute("SELECT * FROM repairs WHERE job LIKE ? ESCAPE '\\' OR imei LIKE ? ESCAPE '\\'",(like,like))]
        out['sales']=[dict(r) for r in self.conn.execute("SELECT * FROM sales WHERE invoice LIKE ? ESCAPE '\\'",(like,))]
        return out
    _LIST_QUERIES={"phones":"SELECT * FROM phones ORDER BY id DESC","accessories":"SELECT * FROM accessories ORDER BY id DESC","customers":"SELECT * FROM customers ORDER BY id DESC","suppliers":"SELECT * FROM suppliers ORDER BY id DESC","sales":"SELECT * FROM sales ORDER BY id DESC","repairs":"SELECT * FROM repairs ORDER BY id DESC","installments":"SELECT * FROM installments ORDER BY id DESC","expenses":"SELECT * FROM expenses ORDER BY id DESC","warranty_claims":"SELECT * FROM warranty_claims ORDER BY id DESC","purchases":"SELECT * FROM purchases ORDER BY id DESC"}
    def list_rows(self,table):
        self.require()
        q=self._LIST_QUERIES.get(table)
        if not q: raise ValueError("Invalid table")
        return [dict(r) for r in self.conn.execute(q)]
    def backup(self,path):
        self.require("Admin","Manager")
        if os.path.abspath(path)==os.path.abspath(self.db): raise ValueError("Backup path cannot be the live database file")
        self.conn.commit()
        dest=sqlite3.connect(path)
        try: self.conn.backup(dest)
        finally: dest.close()
        self.audit("backup",path); self.conn.commit(); return path
    def restore(self,path):
        self.require("Admin")
        if not os.path.isfile(path) or os.path.getsize(path)==0: raise ValueError("Backup file not found or empty")
        # validate BEFORE touching the live database
        try:
            chk=sqlite3.connect(f"file:{path}?mode=ro",uri=True)
            try:
                if chk.execute("PRAGMA integrity_check").fetchone()[0]!="ok": raise ValueError("Backup file is corrupted")
                tables={r[0] for r in chk.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            finally: chk.close()
        except sqlite3.DatabaseError: raise ValueError("Selected file is not a valid shop backup database")
        required={"users","phones","customers","sales","settings"}
        if not required.issubset(tables): raise ValueError("Selected file is not a Mobile Shop backup (missing tables)")
        self.conn.commit(); self.conn.close()
        shutil.copyfile(self.db,self.db+".pre-restore.bak")  # safety copy of pre-restore data
        shutil.copyfile(path,self.db)
        self.conn=sqlite3.connect(self.db); self.conn.row_factory=sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON"); self._schema()
        # keep the session only if this account still exists and is active in the restored data
        keep=None
        if self.user:
            r=self.conn.execute("SELECT * FROM users WHERE id=? AND username=? AND active=1",(self.user["id"],self.user["username"])).fetchone()
            keep=dict(r) if r else None
        self.user=keep
        self.audit("restore",path); self.conn.commit()
    def export_csv(self,table,path):
        rows=self.list_rows(table)
        with open(path,'w',newline='',encoding='utf-8') as f:
            if rows:
                w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
        return path
    def invoice_html(self,sale_id,path):
        self.require()
        s=self.conn.execute("SELECT * FROM sales WHERE id=?",(sale_id,)).fetchone()
        if not s: raise ValueError("Sale not found")
        items=self.conn.execute("SELECT * FROM sale_items WHERE sale_id=?",(sale_id,)).fetchall()
        rows="".join(f"<tr><td>{html.escape(i['name'])}</td><td>{i['qty']}</td><td>{i['price']:,.0f}</td></tr>" for i in items)
        import base64,os as _os
        _lp=_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))),'assets','logo-invoice.png')
        _logo=('<img src="data:image/png;base64,'+base64.b64encode(open(_lp,'rb').read()).decode()+'" width="360">') if _os.path.exists(_lp) else ''
        doc=f"<html><head><title>Abid Ali Mobile Shop Invoice</title></head><body>{_logo}<h1>{html.escape(self.setting('shop_name'))}</h1><p>Owner: {html.escape(self.setting('owner_name') or 'Abid Ali')}</p><p>{s['invoice']} {s['date']} {html.escape(s['payment'])}</p><table border=1>{rows}</table><h2>PKR {s['total']:,.0f}</h2><p>{html.escape(self.setting('footer'))}</p></body></html>"
        open(path,'w',encoding='utf-8').write(doc); return path
    def seed_sample(self):
        # Sample data only on a completely fresh database — never resurrect it
        # into a real shop database that happens to have zero phones.
        for t in ("phones","customers","sales"):
            if self.conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]: return
        self._seeding=True
        try: self._seed_sample_inner()
        finally: self._seeding=False
    def _seed_sample_inner(self):
        sup=self.add_supplier("City Mobile Wholesale","City Mobiles","0300-1111111","Main Bazaar","Layyah")
        cust=[self.add_customer(n,p,"","","Layyah") for n,p in [("Ali Raza","0300-1234567"),("Fatima Noor","0301-2345678"),("Usman Khan","0302-3456789"),("Ayesha Bibi","0303-4567890")]]
        phones=[("Samsung","Galaxy A55","8/256","Navy","356938035643809",78000,92000),("Apple","iPhone 13","128GB","Midnight","356938035643810",145000,168000),
        ("Xiaomi","Redmi Note 13","8/256","Black","356938035643811",46000,54500),("Infinix","Hot 40i","8/128","Gold","356938035643812",28000,33500),
        ("Vivo","Y28","8/256","Green","356938035643813",52000,61000),("Oppo","A58","6/128","Blue","356938035643814",43000,50500)]
        pids=[self.add_phone(b,m,v,c,"New",imei,"",cp,sp,sup) for b,m,v,c,imei,cp,sp in phones]
        acc=[self.add_accessory(n,cat,"Generic","All",q,cp,sp) for n,cat,q,cp,sp in [("Fast charger 25W","Charger",40,1500,2500),("Screen protector","Protector",100,300,800),("USB-C cable","Cable",60,400,900),("Phone cover","Cover",35,500,1200)]]
        self.sell(cust[0],[('phone',pids[0]),('accessory',acc[0],1),('accessory',acc[1],1)],"EasyPaisa",1300)
        self.sell(cust[1],[('phone',pids[1])],"Cash")
        self.create_installment(pids[2],cust[2],54500,10000,6)
        self.create_repair(cust[3],"Samsung","A32","","Screen broken","SIM tray",8500,2000,(date.today()+timedelta(days=2)).isoformat(),"Technician Demo")
        self.add_expense("Electricity",18500,"LESCO","Sample")
