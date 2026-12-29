"""Premium dark Tkinter GUI matching Figma design B2eIj4leEkJmG8WxiBNW6V."""
import tkinter as tk, os
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import date
from core.service import Shop, PAYMENTS, ROLES

BG="#070B14"; SIDE="#0B1220"; CARD="#141E30"; CARD2="#0F1728"; TEAL="#12C9B5"; BLUE="#2E8CFF"
AMBER="#F59E0B"; RED="#F05252"; GREEN="#22C55E"; TEXT="#FFFFFF"; MUTED="#8FA3BF"; LINE="#22314D"
FONT="Segoe UI"
def money(v): return f"PKR {v:,.0f}"

class App(tk.Tk):
    def __init__(self,shop=None):
        super().__init__(); self.title("Abid Ali Mobile Shop — Management System"); self.geometry("1440x900"); self.minsize(1180,720)
        self.configure(bg=BG); self.shop=shop or Shop("mobile_shop.db"); self.shop.seed_sample()
        self.current="Dashboard"; self.cart=[]; self.payment="EasyPaisa"
        self._style(); self._load_logo(); self.show_login()
    def _load_logo(self):
        self._logo_img=None; self._logo_small=None
        base=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets')
        try:
            ico=os.path.join(base,'app-icon.ico')
            if os.path.exists(ico): self.iconbitmap(ico)
        except Exception: pass
        try:
            self._logo_img=tk.PhotoImage(file=os.path.join(base,'logo-128.png'))
            self._logo_small=tk.PhotoImage(file=os.path.join(base,'logo-48.png'))
            self.iconphoto(True,self._logo_img)
        except Exception: pass
    def _style(self):
        s=ttk.Style(); s.theme_use("clam")
        s.configure("Treeview",background=CARD,foreground=TEXT,fieldbackground=CARD,rowheight=34,borderwidth=0,font=(FONT,10))
        s.configure("Treeview.Heading",background=CARD2,foreground=MUTED,font=(FONT,9,"bold"),borderwidth=0)
        s.map("Treeview",background=[("selected",TEAL)],foreground=[("selected","#04201C")])
    def clear(self):
        for w in self.winfo_children(): w.destroy()
    def btn(self,p,text,cmd,bg=TEAL,fg="#04201C",w=None):
        b=tk.Button(p,text=text,command=cmd,bg=bg,fg=fg,relief="flat",font=(FONT,10,"bold"),padx=16,pady=9,cursor="hand2",activebackground=bg,activeforeground=fg)
        if w: b.configure(width=w)
        return b
    def entry(self,p,show=None):
        e=tk.Entry(p,bg=CARD2,fg=TEXT,insertbackground=TEXT,relief="flat",font=(FONT,11),show=show or "")
        e.configure(highlightthickness=1,highlightbackground=LINE,highlightcolor=TEAL); return e
    def label(self,p,text,size=11,color=TEXT,bold=False):
        return tk.Label(p,text=text,bg=p.cget("bg"),fg=color,font=(FONT,size,"bold" if bold else "normal"))
    # ---------- login / first run ----------
    def show_login(self):
        self.clear(); self.configure(bg=BG)
        left=tk.Frame(self,bg=SIDE,width=620,height=620); left.place(x=110,y=130)
        tk.Label(left,image=self._logo_img,bg=SIDE).place(x=48,y=30) if self._logo_img else tk.Label(left,text="AA",bg=SIDE,fg=TEAL,font=(FONT,34,"bold")).place(x=48,y=42)
        tk.Label(left,text="Abid Ali Mobile Shop",bg=SIDE,fg=TEXT,font=(FONT,30,"bold")).place(x=48,y=175)
        tk.Label(left,text="Management System",bg=SIDE,fg=TEAL,font=(FONT,36,"bold")).place(x=48,y=225)
        tk.Label(left,text="Inventory  •  POS  •  Repairs  •  Installments",bg=SIDE,fg=MUTED,font=(FONT,12)).place(x=48,y=290)
        tk.Label(left,text="Layyah, Pakistan",bg=SIDE,fg=MUTED,font=(FONT,11)).place(x=48,y=540)
        right=tk.Frame(self,bg=CARD,width=500,height=560); right.place(x=820,y=160)
        first=not self.shop.has_users()
        tk.Label(right,text="Create Admin Account" if first else "Welcome back",bg=CARD,fg=TEXT,font=(FONT,24,"bold")).place(x=44,y=42)
        tk.Label(right,text="First run — set your own password. No default password." if first else "Sign in to continue",bg=CARD,fg=MUTED,font=(FONT,11)).place(x=44,y=84)
        y=140; self._login={}
        fields=[("Full name","name"),("Username","username"),("Password","password")] if first else [("Username","username"),("Password","password")]
        for lab,key in fields:
            tk.Label(right,text=lab,bg=CARD,fg=MUTED,font=(FONT,10,"bold")).place(x=44,y=y)
            e=self.entry(right,show="•" if key=="password" else None); e.place(x=44,y=y+26,width=412,height=46)
            self._login[key]=e; y+=92
        self.btn(right,"Create Admin & Sign In  →" if first else "Sign In  →",self.do_login).place(x=44,y=y+6,width=412,height=52)
        tk.Label(right,text="Admin  •  Manager  •  Salesman  •  Technician  •  Accountant",bg=CARD,fg=MUTED,font=(FONT,9)).place(x=44,y=y+78)
    def do_login(self):
        try:
            if not self.shop.has_users():
                self.shop.create_first_admin(self._login['name'].get(),self._login['username'].get(),self._login['password'].get())
            self.shop.login(self._login['username'].get(),self._login['password'].get())
            self.show_main("Dashboard")
        except Exception as ex: messagebox.showerror("Login",str(ex))
    # ---------- shell ----------
    def show_main(self,page):
        self.current=page; self.clear()
        side=tk.Frame(self,bg=SIDE,width=238); side.pack(side="left",fill="y"); side.pack_propagate(False)
        (tk.Label(side,image=self._logo_small,bg=SIDE).pack(anchor="w",padx=22,pady=(18,4)) if self._logo_small else None)
        tk.Label(side,text="ABID ALI",bg=SIDE,fg=TEXT,font=(FONT,15,"bold")).pack(anchor="w",padx=22,pady=(0,0))
        tk.Label(side,text="Mobile Shop",bg=SIDE,fg=TEAL,font=(FONT,10,"bold")).pack(anchor="w",padx=22,pady=(0,26))
        pages=["Dashboard","Inventory","Sales POS","Customers","Repairs","Installments","Reports","Settings"]
        self.nav={}
        for name in pages:
            active=name==page
            b=tk.Button(side,text={"Dashboard":"▦","Inventory":"📱","Sales POS":"🛒","Customers":"👥","Repairs":"🔧","Installments":"🗓","Reports":"📊","Settings":"⚙"}.get(name,"•")+"  "+name,command=lambda n=name:self.show_main(n),
                bg=TEAL if active else SIDE,fg="#04201C" if active else MUTED,relief="flat",anchor="w",
                font=(FONT,11,"bold" if active else "normal"),padx=16,pady=11,cursor="hand2",activebackground=TEAL)
            b.pack(fill="x",padx=14,pady=3); self.nav[name]=b
        user=tk.Frame(side,bg=CARD); user.pack(side="bottom",fill="x",padx=14,pady=16)
        u=self.shop.user or {"name":"Demo","role":"Admin"}
        tk.Label(user,text=u["name"],bg=CARD,fg=TEXT,font=(FONT,11,"bold")).pack(anchor="w",padx=14,pady=(12,0))
        tk.Label(user,text=f"{u['role']}  •  Layyah",bg=CARD,fg=MUTED,font=(FONT,9)).pack(anchor="w",padx=14)
        tk.Label(user,text="● Online",bg=CARD,fg=GREEN,font=(FONT,9,"bold")).pack(anchor="w",padx=14,pady=(2,10))
        self.btn(side,"Log out",self.logout,bg=CARD,fg=TEXT).pack(side="bottom",fill="x",padx=14)
        self.content=tk.Frame(self,bg=BG); self.content.pack(side="right",fill="both",expand=True)
        self._header(page)
        self.page=tk.Frame(self.content,bg=BG); self.page.pack(fill="both",expand=True,padx=34,pady=8)
        {"Dashboard":self.p_dashboard,"Inventory":self.p_inventory,"Sales POS":self.p_pos,"Customers":self.p_customers,
         "Repairs":self.p_repairs,"Installments":self.p_installments,"Reports":self.p_reports,"Settings":self.p_settings}[page]()
    def _header(self,page):
        h=tk.Frame(self.content,bg=BG); h.pack(fill="x",padx=34,pady=(26,8))
        left=tk.Frame(h,bg=BG); left.pack(side="left")
        tk.Label(left,text=page,bg=BG,fg=TEXT,font=(FONT,26,"bold")).pack(anchor="w")
        sub={"Dashboard":f"{date.today().strftime('%A, %d %B %Y')}  •  Abid Ali Mobile Shop overview","Sales POS":"Scan IMEI, add accessories, complete sale"}.get(page,"Abid Ali Mobile Shop")
        tk.Label(left,text=sub,bg=BG,fg=MUTED,font=(FONT,10)).pack(anchor="w")
        self.btn(h,"+  New",lambda:self.show_main("Inventory")).pack(side="right",padx=(12,0))
        self.search_entry=self.entry(h); self.search_entry.insert(0,"Search IMEI, customer...")
        self.search_entry.pack(side="right",ipady=8,ipadx=8); self.search_entry.bind("<Return>",self.global_search)
    def global_search(self,_=None):
        term=self.search_entry.get().strip(); res=self.shop.search(term)
        lines=[]
        for k,rows in res.items():
            for r in rows[:5]: lines.append(f"{k}: {r}")
        messagebox.showinfo("Search",("\n".join(lines)[:1800] or "No results"))
    def logout(self): self.shop.logout(); self.show_login()
    def card(self,p,x,y,w,h,color=TEAL):
        c=tk.Frame(p,bg=CARD,width=w,height=h); c.place(x=x,y=y)
        tk.Frame(c,bg=color,height=4,width=w).place(x=0,y=0); return c
    def table(self,p,cols,widths,height=12):
        t=ttk.Treeview(p,columns=cols,show="headings",height=height)
        for c,w in zip(cols,widths): t.heading(c,text=c.upper()); t.column(c,width=w,anchor="w")
        t.pack(fill="both",expand=True,pady=8); return t
    # ---------- pages ----------
    def p_dashboard(self):
        d=self.shop.dashboard(); role=self.shop.user["role"] if self.shop.user else "Admin"
        cards=[("TODAY'S SALES",money(d["today_sales"]),"▲ Live from POS",TEAL),
               ("TODAY'S PROFIT",money(d["today_profit"]) if role in ("Admin","Manager","Accountant") else "Hidden","Admin only",GREEN),
               ("PHONES IN STOCK",str(d["phones_in_stock"]),f"{d['low_stock']} low-stock items",BLUE),
               ("PENDING REPAIRS",str(d["pending_repairs"]),f"{d['overdue_installments']} overdue qist",AMBER)]
        for i,(lab,val,sub,col) in enumerate(cards):
            c=self.card(self.page,i*278,6,262,112,col)
            tk.Label(c,text=lab,bg=CARD,fg=MUTED,font=(FONT,9,"bold")).place(x=18,y=18)
            tk.Label(c,text=val,bg=CARD,fg=TEXT,font=(FONT,22,"bold")).place(x=18,y=42)
            tk.Label(c,text=sub,bg=CARD,fg=col,font=(FONT,9,"bold")).place(x=18,y=80)
        chart=self.card(self.page,0,140,720,300,BG)
        tk.Label(chart,text="Sales — last 7 days",bg=CARD,fg=TEXT,font=(FONT,13,"bold")).place(x=20,y=16)
        cv=tk.Canvas(chart,bg=CARD,highlightthickness=0,width=680,height=230); cv.place(x=20,y=52)
        from datetime import timedelta
        sales=self.shop.list_rows("sales")
        days=[date.today()-timedelta(days=6-i) for i in range(7)]
        vals=[sum(x["total"] for x in sales if x["date"]==d.isoformat() and x["status"]=="Completed") for d in days]
        peak=max(vals) or 1
        for i,(day,v) in enumerate(zip(days,vals)):
            h=int(170*v/peak); x=40+i*92
            cv.create_rectangle(x,210-h,x+48,210,fill=TEAL if day==date.today() else BLUE,outline="")
            cv.create_text(x+24,224,text=day.strftime("%a"),fill=MUTED,font=(FONT,9))
            if v: cv.create_text(x+24,200-h,text=f"{v:,.0f}",fill=TEXT,font=(FONT,8))
        att=self.card(self.page,740,140,360,300,BG)
        tk.Label(att,text="Needs attention",bg=CARD,fg=TEXT,font=(FONT,13,"bold")).place(x=20,y=16)
        alerts=[("Installments overdue",f"{d['overdue_installments']} schedules",RED),("Warranty expiring",f"{d['warranty_expiring']} in 30 days",AMBER),
                ("Low stock",f"{d['low_stock']} accessories",BLUE),("Repairs pending",f"{d['pending_repairs']} jobs",GREEN)]
        for i,(a,b,col) in enumerate(alerts):
            box=tk.Frame(att,bg=CARD2,width=320,height=52); box.place(x=20,y=56+i*60)
            tk.Label(box,text=a,bg=CARD2,fg=TEXT,font=(FONT,10,"bold")).place(x=14,y=8)
            tk.Label(box,text=b,bg=CARD2,fg=col,font=(FONT,9,"bold")).place(x=14,y=29)
        tk.Label(self.page,text="Recent sales",bg=BG,fg=TEXT,font=(FONT,14,"bold")).place(x=0,y=458)
        wrap=tk.Frame(self.page,bg=BG); wrap.place(x=0,y=488,width=1100,height=170)
        t=self.table(wrap,["Invoice","Customer","Payment","Total","Status"],[180,260,220,220,180],4)
        cust={c["id"]:c["name"] for c in self.shop.list_rows("customers")}
        for s in self.shop.list_rows("sales")[:4]: t.insert("","end",values=(s["invoice"],cust.get(s["customer_id"],""),s["payment"],money(s["total"]),s["status"]))
    def p_inventory(self):
        bar=tk.Frame(self.page,bg=BG); bar.pack(fill="x")
        self.btn(bar,"+ Add Phone (IMEI)",self.add_phone_dialog).pack(side="left",padx=(0,10))
        self.btn(bar,"+ Accessory",self.add_accessory_dialog,bg=CARD,fg=TEXT).pack(side="left",padx=(0,10))
        self.btn(bar,"Purchase / Supplier",self.purchase_dialog,bg=CARD,fg=TEXT).pack(side="left")
        t=self.table(self.page,["Brand","Model","Variant","IMEI","Status","Purchase","Sale"],[150,190,130,220,150,140,140],14)
        for p in self.shop.list_rows("phones"): t.insert("","end",values=(p["brand"],p["model"],p["variant"],p["imei1"],p["status"],money(p["purchase_price"]),money(p["sale_price"])))
        tk.Label(self.page,text="Accessories",bg=BG,fg=TEXT,font=(FONT,13,"bold")).pack(anchor="w")
        t2=self.table(self.page,["Name","Category","Qty","Sale"],[360,240,140,180],5)
        for a in self.shop.list_rows("accessories"): t2.insert("","end",values=(a["name"],a["category"],a["qty"],money(a["sale_price"])))
    def ask(self,title,fields):
        win=tk.Toplevel(self); win.title(title); win.configure(bg=CARD); win.geometry("460x"+str(90+len(fields)*76)); win.grab_set()
        entries={}
        for i,f in enumerate(fields):
            tk.Label(win,text=f,bg=CARD,fg=MUTED,font=(FONT,10,"bold")).place(x=28,y=22+i*76)
            e=self.entry(win); e.place(x=28,y=48+i*76,width=404,height=40); entries[f]=e
        result={}
        def ok(): result.update({k:v.get().strip() for k,v in entries.items()}); win.destroy()
        self.btn(win,"Save",ok).place(x=28,y=34+len(fields)*76,width=404,height=46)
        self.wait_window(win); return result
    def add_phone_dialog(self):
        d=self.ask("Add Phone",["Brand","Model","Variant","Colour","IMEI-1","IMEI-2","Purchase Price","Sale Price"])
        if not d: return
        try: self.shop.add_phone(d["Brand"],d["Model"],d["Variant"],d["Colour"],"New",d["IMEI-1"],d["IMEI-2"],float(d["Purchase Price"]),float(d["Sale Price"])); self.show_main("Inventory")
        except Exception as ex: messagebox.showerror("Inventory",str(ex))
    def add_accessory_dialog(self):
        d=self.ask("Add Accessory",["Name","Category","Brand","Compatible","Quantity","Purchase Price","Sale Price"])
        if not d: return
        try: self.shop.add_accessory(d["Name"],d["Category"],d["Brand"],d["Compatible"],int(d["Quantity"]),float(d["Purchase Price"]),float(d["Sale Price"])); self.show_main("Inventory")
        except Exception as ex: messagebox.showerror("Accessory",str(ex))
    def purchase_dialog(self):
        d=self.ask("Supplier",["Supplier Name","Company","Phone","City"])
        if d:
            try: self.shop.add_supplier(d["Supplier Name"],d["Company"],d["Phone"],"",d["City"]); messagebox.showinfo("Supplier","Supplier saved. Add phones/accessories to stock.")
            except Exception as ex: messagebox.showerror("Supplier",str(ex))
    def p_pos(self):
        left=self.card(self.page,0,6,700,620,BG)
        tk.Label(left,text="Scan IMEI or search accessory",bg=CARD,fg=TEXT,font=(FONT,13,"bold")).place(x=24,y=20)
        self.pos_entry=self.entry(left); self.pos_entry.place(x=24,y=56,width=650,height=48)
        self.pos_entry.bind("<Return>",lambda e:self.pos_add())
        self.btn(left,"Add to Bill",self.pos_add).place(x=24,y=116,width=180,height=44)
        wrap=tk.Frame(left,bg=CARD); wrap.place(x=24,y=176,width=650,height=250)
        self.cart_table=self.table(wrap,["Item","Qty","Price","Total"],[330,80,120,120],7)
        self.pos_total=tk.Label(left,text="GRAND TOTAL   PKR 0",bg=CARD,fg=TEAL,font=(FONT,20,"bold")); self.pos_total.place(x=24,y=520)
        right=self.card(self.page,724,6,376,620,BG)
        tk.Label(right,text="Customer",bg=CARD,fg=TEXT,font=(FONT,14,"bold")).place(x=24,y=20)
        customers=self.shop.list_rows("customers")
        self.pos_customer=ttk.Combobox(right,values=[f"{c['id']} - {c['name']} • {c['phone']}" for c in customers],font=(FONT,10))
        self.pos_customer.place(x=24,y=56,width=328,height=40)
        if customers: self.pos_customer.current(0)
        tk.Label(right,text="Payment method",bg=CARD,fg=MUTED,font=(FONT,10,"bold")).place(x=24,y=124)
        self.pay_buttons={}
        for i,pay in enumerate(["Cash","EasyPaisa","JazzCash","Bank Transfer","Card","Mixed"]):
            b=self.btn(right,pay,lambda p=pay:self.set_payment(p),bg=TEAL if pay==self.payment else CARD2,fg="#04201C" if pay==self.payment else TEXT)
            b.place(x=24+(i%2)*168,y=156+(i//2)*58,width=160,height=48); self.pay_buttons[pay]=b
        tk.Label(right,text="Warranty: Company 12 months",bg=CARD,fg=GREEN,font=(FONT,10,"bold")).place(x=24,y=348)
        self.btn(right,"Complete Sale  →",self.complete_sale).place(x=24,y=470,width=328,height=56)
        self.btn(right,"Hold bill",self.hold_bill,bg=CARD2,fg=TEXT).place(x=24,y=540,width=160,height=48)
        self.btn(right,"Remove last item",self.remove_last,bg=CARD2,fg=TEXT).place(x=192,y=540,width=160,height=48)
        self.refresh_cart()
    def set_payment(self,p):
        self.payment=p
        chosen=self.pos_customer.get() if hasattr(self,"pos_customer") else ""
        self.show_main("Sales POS")
        if chosen:
            vals=list(self.pos_customer["values"])
            if chosen in vals: self.pos_customer.current(vals.index(chosen))
    def pos_add(self):
        term=self.pos_entry.get().strip()
        if not term: return
        try:
            phones=[p for p in self.shop.list_rows("phones") if term in (p["imei1"],p["imei2"] or "") or term.lower() in f"{p['brand']} {p['model']}".lower()]
            acc=[a for a in self.shop.list_rows("accessories") if term.lower() in a["name"].lower()]
            if phones and phones[0]["status"]=="In Stock":
                if any(k=='phone' and r==phones[0]["id"] for k,r,n,q,pr in self.cart):
                    raise ValueError("This phone is already in the bill")
                self.cart.append(('phone',phones[0]["id"],f"{phones[0]['brand']} {phones[0]['model']}",1,phones[0]["sale_price"]))
            elif acc:
                for idx,(k,r,n,q,pr) in enumerate(self.cart):
                    if k=='accessory' and r==acc[0]["id"]:
                        self.cart[idx]=(k,r,n,q+1,pr); break
                else: self.cart.append(('accessory',acc[0]["id"],acc[0]["name"],1,acc[0]["sale_price"]))
            else: raise ValueError("Item not found or not In Stock")
            self.refresh_cart()
        except Exception as ex: messagebox.showerror("POS",str(ex))
    def refresh_cart(self):
        if not hasattr(self,"cart_table"): return
        for i in self.cart_table.get_children(): self.cart_table.delete(i)
        total=0
        for kind,ref,name,qty,price in self.cart:
            self.cart_table.insert("","end",values=(name,qty,f"{price:,.0f}",f"{qty*price:,.0f}")); total+=qty*price
        self.pos_total.configure(text=f"GRAND TOTAL   {money(total)}")
    def complete_sale(self):
        try:
            if not self.cart: raise ValueError("Bill is empty")
            cid=int(self.pos_customer.get().split(" -")[0])
            items=[(k,r) if k=='phone' else (k,r,q) for k,r,n,q,p in self.cart]
            res=self.shop.sell(cid,items,self.payment)
            messagebox.showinfo("Sale complete",f"{res['invoice']}  {money(res['total'])}")
            self.cart=[]; self.show_main("Dashboard")
        except Exception as ex: messagebox.showerror("POS",str(ex))
    def remove_last(self):
        if self.cart: self.cart.pop(); self.refresh_cart()
    def hold_bill(self):
        try: self.shop.hold_bill(str(self.cart)); messagebox.showinfo("POS","Bill held")
        except Exception as ex: messagebox.showerror("POS",str(ex))
    def p_customers(self):
        self.btn(self.page,"+ Add Customer",self.add_customer_dialog).pack(anchor="w")
        t=self.table(self.page,["Name","Phone","CNIC","City","Notes"],[280,220,220,180,240],16)
        for c in self.shop.list_rows("customers"): t.insert("","end",values=(c["name"],c["phone"],c["cnic"],c["city"],c["notes"]))
    def add_customer_dialog(self):
        d=self.ask("Add Customer",["Name","Phone","CNIC","City"])
        if d:
            try: self.shop.add_customer(d["Name"],d["Phone"],d["CNIC"],"",d["City"]); self.show_main("Customers")
            except Exception as ex: messagebox.showerror("Customer",str(ex))
    def p_repairs(self):
        bar=tk.Frame(self.page,bg=BG); bar.pack(fill="x")
        self.btn(bar,"+ New Repair Job",self.add_repair_dialog).pack(side="left",padx=(0,10))
        self.btn(bar,"Mark Ready / Delivered",self.repair_next,bg=CARD,fg=TEXT).pack(side="left")
        t=self.table(self.page,["Job","Brand","Model","Fault","Estimate","Advance","Status","Promised"],[120,140,150,280,130,120,160,140],16)
        self.repair_table=t
        for r in self.shop.list_rows("repairs"): t.insert("","end",iid=str(r["id"]),values=(r["job"],r["brand"],r["model"],r["fault"],money(r["estimate"]),money(r["advance"]),r["status"],r["promised"]))
    def add_repair_dialog(self):
        d=self.ask("Repair Job",["Customer ID","Brand","Model","Fault","Estimate","Advance","Promised Date"])
        if d:
            try: self.shop.create_repair(int(d["Customer ID"]),d["Brand"],d["Model"],"",d["Fault"],"",float(d["Estimate"]),float(d["Advance"]),d["Promised Date"]); self.show_main("Repairs")
            except Exception as ex: messagebox.showerror("Repair",str(ex))
    def repair_next(self):
        sel=self.repair_table.selection()
        if not sel: return
        rid=int(sel[0]); rows={r["id"]:r for r in self.shop.list_rows("repairs")}; cur=rows[rid]["status"]
        if cur in ("Delivered","Cancelled"):
            messagebox.showinfo("Repairs",f"This job is {cur} and cannot be changed."); return
        nxt={"Received":"In Diagnosis","In Diagnosis":"In Repair","Waiting for Part":"In Repair","In Repair":"Ready","Ready":"Delivered"}[cur]
        try:
            self.shop.repair_status(rid,nxt,final_cost=rows[rid]["estimate"],paid=rows[rid]["estimate"]); self.show_main("Repairs")
        except Exception as ex: messagebox.showerror("Repairs",str(ex))
    def p_installments(self):
        bar=tk.Frame(self.page,bg=BG); bar.pack(fill="x")
        self.btn(bar,"Record Qist Payment",self.pay_qist).pack(side="left")
        t=self.table(self.page,["Plan","Customer","Total","Advance","Installments","Monthly","Balance","Status"],[100,220,150,140,150,140,150,140],16)
        self.qist_table=t; cust={c["id"]:c["name"] for c in self.shop.list_rows("customers")}
        for p in self.shop.list_rows("installments"):
            t.insert("","end",iid=str(p["id"]),values=(p["id"],cust.get(p["customer_id"],""),money(p["total"]),money(p["advance"]),p["n"],money(p["amount"]),money(self.shop.installment_balance(p["id"])),p["status"]))
    def pay_qist(self):
        sel=self.qist_table.selection()
        if not sel: return
        amount=simpledialog.askfloat("Qist Payment","Amount (PKR)")
        if amount:
            try: bal=self.shop.pay_installment(int(sel[0]),amount,"Cash"); messagebox.showinfo("Qist",f"Remaining {money(bal)}"); self.show_main("Installments")
            except Exception as ex: messagebox.showerror("Qist",str(ex))
    def p_reports(self):
        pl=self.shop.report_pl()
        cards=[("Sales Profit",pl["sales_profit"],TEAL),("Repair Income",pl["repair_income"],BLUE),("Qist Collected",pl["installment_collected"],GREEN),("Expenses",pl["expenses"],RED),("Net Profit",pl["net"],AMBER)]
        for i,(lab,val,col) in enumerate(cards[:4]):
            c=self.card(self.page,i*278,6,262,112,col)
            tk.Label(c,text=lab.upper(),bg=CARD,fg=MUTED,font=(FONT,9,"bold")).place(x=18,y=18)
            tk.Label(c,text=money(val),bg=CARD,fg=TEXT,font=(FONT,20,"bold")).place(x=18,y=48)
        bar=tk.Frame(self.page,bg=BG); bar.place(x=0,y=150)
        self.btn(bar,"Export Sales CSV",lambda:self.export("sales")).pack(side="left",padx=(0,10))
        self.btn(bar,"Export Stock CSV",lambda:self.export("phones"),bg=CARD,fg=TEXT).pack(side="left",padx=(0,10))
        self.btn(bar,"Add Expense",self.add_expense_dialog,bg=CARD,fg=TEXT).pack(side="left")
        wrap=tk.Frame(self.page,bg=BG); wrap.place(x=0,y=220,width=1100,height=380)
        t=self.table(wrap,["Invoice","Date","Salesman","Payment","Total","Status"],[180,160,220,200,180,160],12)
        for s in self.shop.list_rows("sales"): t.insert("","end",values=(s["invoice"],s["date"],s["salesman"],s["payment"],money(s["total"]),s["status"]))
    def export(self,table):
        path=filedialog.asksaveasfilename(defaultextension=".csv")
        if path: self.shop.export_csv(table,path); messagebox.showinfo("Export","Saved")
    def add_expense_dialog(self):
        d=self.ask("Expense",["Category","Amount","Paid To","Notes"])
        if d:
            try: self.shop.add_expense(d["Category"],float(d["Amount"]),d["Paid To"],d["Notes"]); self.show_main("Reports")
            except Exception as ex: messagebox.showerror("Expense",str(ex))
    def p_settings(self):
        tk.Label(self.page,text="Shop settings, users, backup and warranty",bg=BG,fg=MUTED,font=(FONT,11)).pack(anchor="w",pady=(0,16))
        bar=tk.Frame(self.page,bg=BG); bar.pack(fill="x")
        self.btn(bar,"Backup Database",self.backup).pack(side="left",padx=(0,10))
        self.btn(bar,"Restore (Admin)",self.restore,bg=CARD,fg=TEXT).pack(side="left",padx=(0,10))
        self.btn(bar,"Warranty Check by IMEI",self.warranty,bg=CARD,fg=TEXT).pack(side="left",padx=(0,10))
        self.btn(bar,"Add User (Admin)",self.add_user_dialog,bg=CARD,fg=TEXT).pack(side="left")
        t=self.table(self.page,["Name","Username","Role","Active"],[320,280,220,140],10)
        for u in self.shop.users(): t.insert("","end",values=(u["name"],u["username"],u["role"],"Yes" if u["active"] else "No"))
    def backup(self):
        path=filedialog.asksaveasfilename(defaultextension=".db",initialfile="mobile-shop-backup.db")
        if path: self.shop.backup(path); messagebox.showinfo("Backup","Backup saved")
    def restore(self):
        path=filedialog.askopenfilename(filetypes=[("Database","*.db")])
        if path and messagebox.askyesno("Restore","Current data will be replaced. Continue?"):
            try:
                self.shop.restore(path); messagebox.showinfo("Restore","Restored")
                if not self.shop.user: self.show_login()
                else: self.show_main("Settings")
            except Exception as ex: messagebox.showerror("Restore",str(ex))
    def warranty(self):
        imei=simpledialog.askstring("Warranty","IMEI")
        if imei:
            try:
                w=self.shop.warranty_check(imei); messagebox.showinfo("Warranty",f"Active: {w['active']}\nRemaining days: {w['remaining_days']}")
            except Exception as ex: messagebox.showerror("Warranty",str(ex))
    def add_user_dialog(self):
        d=self.ask("Add User",["Name","Username","Password","Phone","Role"])
        if d:
            try: self.shop.create_user(d["Name"],d["Username"],d["Password"],d["Phone"],d["Role"]); self.show_main("Settings")
            except Exception as ex: messagebox.showerror("User",str(ex))

def main():
    App().mainloop()
if __name__=="__main__": main()
