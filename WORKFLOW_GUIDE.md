# JRR Graphics — Order Workflow Guide

How an order flows from acceptance to delivery across the four portals.

## Order Lifecycle

```
Pending → In Review → In Design → Completed → Delivered
```

| Status | Meaning | Set by |
|---|---|---|
| **Pending** | Order accepted, awaiting review / artist assignment | Admin (auto on creation) |
| **In Review** | Request & design notes being reviewed | Admin |
| **In Design** | Artist assigned and working on the design | Admin (auto when assigning artist) / Artist |
| **Completed** | Artist finished the design | Artist |
| **Delivered** | Goods released / handed to client | Admin |

Payment is tracked **separately** from order status (one-to-one with each order) and can be recorded at any point by Accounting.

---

## Step-by-step

### 1. Order Accepted — Admin Staff (`/panel/login/`)
- Open **New Order** (`/panel/orders/create/`)
- Fill in: client (dropdown, Client group only), title, apparel type, quantity, deadline, design notes, optional reference files
- Order is created with status **Pending** and `handled_by` = logged-in admin

### 2. Review — Admin Staff
- On the order detail page use **Update Status** to move **Pending → In Review** (optional; confirms request is legitimate)

### 3. Assign Artist — Admin Staff
- On the order detail page use **Assign to Graphic Artist** (dropdown of the Graphic Artist group)
- Assigning automatically flips status to **In Design**
- The order now appears on that artist's dashboard

### 4. Design Work — Graphic Artist (`/graphic/login/`)
- Artist sees **only their assigned orders** on **My Orders**
- Opens the order detail to view client, apparel type, quantity, deadline, handled-by, design notes, and reference files
- Uses **Update Status** to toggle between **In Design** and **Completed**
- When the design is finished, artist marks it **Completed**

### 5. Payment — Accounting (`/accounting/login/`)
- Accounting sees **all orders** and can open any order to **Record Payment**
- Fields: type (**Cash** / **GCash**), amount, GCash reference number
- Recording sets payment status to **Paid** (or leave Pending if a deposit / unpaid)
- Dashboard shows total orders, paid / pending counts, and total revenue

### 6. Delivery — Admin Staff
- Admin opens the order and uses **Update Status** to mark **Delivered**
- Order lifecycle complete

### 7. Tracking — Client (`/client/login/`)
- Clients register or log in and see **only their own orders**
- They can track status live on **My Orders** / order detail, and download the reference files
- Clients have no edit rights — tracking only

---

## Who can do what (access matrix)

| Action | Admin | Artist | Accounting | Client |
|---|---|---|---|---|
| Create order | ✅ | ❌ | ❌ | ❌ |
| Review / update any status | ✅ | ❌ | ❌ | ❌ |
| Assign artist | ✅ | ❌ | ❌ | ❌ |
| Work on / complete designs | ❌ | ✅ (assigned only) | ❌ | ❌ |
| Record payments | ❌ | ❌ | ✅ | ❌ |
| View revenue stats | ❌ | ❌ | ✅ | ❌ |
| Track own orders | ✅ (all) | ✅ (assigned) | ✅ (all) | ✅ (own only) |

- `jane_admin` / `john_admin` hold all 4 groups, so they can also enter the artist / accounting / client portals.
- Every portal enforces access via a decorator (`admin_login_required`, `artist_required`, `accounting_required`) plus a group check.

---

## Demo flow (try it end-to-end)

1. Log in as **jane_admin** (`/panel/login/`) → **New Order** → pick `helen_client`, T-Shirt, qty 50, deadline +14 days, notes, save (→ Pending)
2. Open the new order → **Assign to Graphic Artist** → `dave_designer` (→ In Design)
3. Log in as **dave_designer** (`/graphic/login/`) → the order is on **My Orders** → open it → **Update Status** → Completed
4. Log in as **alice_accounts** (`/accounting/login/`) → open the order → **Record Payment** (GCash, amount, reference) → dashboard revenue updates
5. Log in as **jane_admin** → open the order → **Update Status** → Delivered
6. Log in as **helen_client** (`/client/login/`) → see the order as Delivered

All accounts use password `12345678`.
