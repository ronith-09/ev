# Multi-Vehicle Support Implementation Guide

## Overview

The Carbonate app now supports **multi-vehicle registration** for a single user. Each vehicle has:
- ✅ Separate wallet (credits & rupees)
- ✅ Separate credit history
- ✅ Separate transaction records
- ✅ Independent status tracking

## Architecture

### Data Model

```
User (1) ──── (N) Vehicle
            │
            ├── (1) Wallet (per vehicle)
            ├── (N) CreditHistory (per vehicle)
            ├── (N) Screenshots (per vehicle)
            └── (N) AdminActions (per vehicle)
```

Each vehicle is isolated - **No data mixing between vehicles**.

---

## Backend Implementation

### Database Schema

All relationships are already optimized:
- `Vehicle` has `user_id` (ForeignKey to User)
- `Wallet` has `vehicle_id` (unique ForeignKey to Vehicle)
- `CreditHistory` has `vehicle_id` (ForeignKey to Vehicle)
- `Screenshot` has `vehicle_id` (ForeignKey to Vehicle)

### API Endpoints

#### Vehicles
```
POST   /vehicles                  → Register new vehicle
GET    /vehicles/my               → Get all user vehicles (new)
GET    /vehicles/{vehicle_id}     → Get vehicle details
DELETE /vehicles/{vehicle_id}     → Delete vehicle
```

#### Wallets (Vehicle-Specific)
```
GET    /wallets/{vehicle_id}              → Get wallet for vehicle
GET    /wallets/{vehicle_id}/summary      → Get wallet summary
```

#### Credits (Vehicle-Specific)
```
GET    /credits/{vehicle_id}/history      → Get credit history
GET    /credits/{vehicle_id}/summary      → Get credit summary
POST   /credits/{vehicle_id}/add          → Add credit entry
GET    /credits/{vehicle_id}/count        → Get credit count
```

### Key Services

#### VehicleService (`services/vehicle_service.py`)
- `create_vehicle()` - Create new vehicle + auto-create wallet
- `get_user_vehicles()` - Fetch all vehicles for user
- `get_vehicle_by_id()` - Get specific vehicle with ownership check
- `delete_vehicle()` - Delete vehicle with ownership validation

#### WalletService (`services/wallet_service.py`)
- `get_wallet_by_vehicle()` - Get wallet (with user ownership check)
- `add_credits()` - Add credits to vehicle wallet
- `deduct_credits()` - Deduct credits from vehicle wallet
- `get_wallet_summary()` - Get wallet summary

#### CreditService (`services/credit_service.py`)
- `add_credit_entry()` - Add credit transaction
- `get_vehicle_credit_history()` - Fetch history (with pagination)
- `get_credit_summary()` - Get credit statistics
- `delete_credit_entry()` - Delete transaction (verified by vehicle_id)

### Security

✅ **User Ownership Verification**
- Every API verifies `vehicle_id` belongs to authenticated user
- Uses `user_id` from JWT token + vehicle ownership check
- Prevents cross-vehicle data access

✅ **Data Isolation**
- All queries filter by `vehicle_id`
- Wallets are unique per vehicle (database constraint)
- Credit history scoped to vehicle_id

---

## Frontend Implementation

### Type Definitions

**Vehicle Types** (`types/vehicle.ts`)
```typescript
interface Vehicle {
  id: number;
  user_id: number;
  vehicle_name: string;
  vehicle_number: string;
  vehicle_type: "2-wheeler" | "3-wheeler";
  status: "pending" | "approved" | "rejected";
  created_at: string;
}
```

**Wallet Types** (`types/wallet.ts`)
```typescript
interface Wallet {
  id: number;
  vehicle_id: number;
  wallet_name: string;
  total_credits: number;
  total_rupees: number;
  created_at: string;
}
```

**Credit Types** (`types/index.ts`)
```typescript
interface CreditHistory {
  id: number;
  vehicle_id: number;
  km: number;
  credits: number;
  rupees: number;
  created_at: string;
}
```

### State Management (Zustand)

#### VehicleStore
```typescript
useVehicleStore.setState({
  vehicles: [],              // All user vehicles
  currentVehicle: null,      // Selected vehicle details
  currentVehicleId: 123,     // Selected vehicle ID (persisted)
})
```
**Actions**: `selectVehicle()`, `addVehicle()`, `removeVehicle()`

#### WalletStore
```typescript
useWalletStore.setState({
  currentWallet: null,
  walletsByVehicle: {        // Cached wallets per vehicle_id
    123: { ...wallet },
    456: { ...wallet },
  }
})
```
**Actions**: `setWalletForVehicle()`, `updateCredits()`

#### CreditStore
```typescript
useCreditStore.setState({
  creditHistory: [],
  creditSummary: {           // Cached summaries per vehicle_id
    123: { total_credits, total_rupees, ... },
  }
})
```

### Custom Hooks

#### useVehicle() (`hooks/useVehicle.ts`)
```typescript
const {
  vehicles,
  currentVehicle,
  currentVehicleId,
  fetchUserVehicles,        // GET /vehicles/my
  fetchVehicleDetails,      // GET /vehicles/{id}
  registerVehicle,          // POST /vehicles
  deleteVehicle,            // DELETE /vehicles/{id}
  selectVehicle,            // Switch vehicle
} = useVehicle();
```

#### useWallet() (`hooks/useWallet.ts`)
```typescript
const {
  currentWallet,
  walletsByVehicle,
  fetchWallet,              // GET /wallets/{vehicle_id}
  fetchWalletSummary,       // GET /wallets/{vehicle_id}/summary
  addCreditsToWallet,       // Update wallet UI
} = useWallet();
```

#### useCredits() (`hooks/useCredits.ts`)
```typescript
const {
  creditHistory,
  creditSummary,
  fetchCreditHistory,       // GET /credits/{vehicle_id}/history
  fetchCreditSummary,       // GET /credits/{vehicle_id}/summary
  addCredit,               // POST /credits/{vehicle_id}/add
  getCreditCount,          // GET /credits/{vehicle_id}/count
} = useCredits();
```

### UI Components

#### VehicleSelector Component
**Location**: `components/dashboard/VehicleSelector.tsx`

Features:
- 📱 Dropdown showing all vehicles
- ✨ Current vehicle highlighted
- 🎯 Vehicle name + registration number
- 🟢 Status badge (Approved/Pending/Rejected)
- ➕ "Add New Vehicle" button at bottom
- 🎯 Click to instantly switch vehicle

**Usage**:
```tsx
<VehicleSelector
  vehicles={vehicles}
  currentVehicle={currentVehicle}
  onSelectVehicle={handleSelectVehicle}
  onAddVehicle={handleAddVehicle}
/>
```

#### Updated Dashboard
**Location**: `app/dashboard/page.tsx`

**Flow**:
1. Navbar displays VehicleSelector at top
2. User selects vehicle from dropdown
3. Dashboard reloads data for selected vehicle:
   - Vehicle details
   - Wallet balance
   - Credit summary
   - Transaction history
4. All components show data for **current vehicle only**

**Components Used**:
- `Navbar` - Navigation with VehicleSelector
- `VehicleCard` - Display current vehicle info
- `WalletCard` - Show balance (credits & rupees)
- `CreditHistoryTable` - List transactions
- `ScreenshotUpload` - Upload proof
- `Sidebar` - Navigation menu

### Data Flow

```
┌─────────────────────────────────────────┐
│     User Logs In                        │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  Initialize: Fetch all vehicles         │
│  GET /vehicles/my                       │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  Auto-select first vehicle or last used │
│  (stored in localStorage)               │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  Load vehicle data:                     │
│  - GET /vehicles/{id}                   │
│  - GET /wallets/{id}                    │
│  - GET /credits/{id}/summary            │
│  - GET /credits/{id}/history            │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  Display Dashboard                      │
│  (showing current vehicle data)         │
└──────────────┬──────────────────────────┘
               │
               ▼ (User clicks to select another vehicle)
┌─────────────────────────────────────────┐
│  Switch Vehicle                         │
│  Save to localStorage (currentVehicleId)│
│  Dispatcher: 'vehicleChanged' event     │
└──────────────┬──────────────────────────┘
               │
               ▼
│  Repeat: Load all data for new vehicle
```

### Local Storage

```javascript
// Persisted vehicle selection
localStorage.setItem("currentVehicleId", vehicleId);

// Retrieved on app reload
const vehicleId = localStorage.getItem("currentVehicleId");
```

---

## Usage Examples

### Register a Vehicle

**Backend**:
```bash
POST /vehicles HTTP/1.1
Authorization: Bearer {token}
Content-Type: application/json

{
  "vehicle_name": "My EV",
  "vehicle_number": "DL-01-AB-1234",
  "vehicle_type": "2-wheeler"
}
```

**Frontend**:
```typescript
const vehicle = await registerVehicle(token, {
  vehicle_name: "My EV",
  vehicle_number: "DL-01-AB-1234",
  vehicle_type: "2-wheeler",
});
```

### Fetch All Vehicles
```bash
GET /vehicles/my HTTP/1.1
Authorization: Bearer {token}
```

Response:
```json
[
  {
    "id": 1,
    "user_id": 100,
    "vehicle_name": "Bike 1",
    "vehicle_number": "DL-01-AB-1234",
    "vehicle_type": "2-wheeler",
    "status": "approved",
    "created_at": "2024-01-15T10:30:00"
  },
  {
    "id": 2,
    "user_id": 100,
    "vehicle_name": "Scooter",
    "vehicle_number": "DL-01-CD-5678",
    "vehicle_type": "2-wheeler",
    "status": "pending",
    "created_at": "2024-01-20T14:45:00"
  }
]
```

### Get Vehicle Details with Wallet

```bash
GET /vehicles/1 HTTP/1.1
Authorization: Bearer {token}
```

Response:
```json
{
  "id": 1,
  "user_id": 100,
  "vehicle_name": "Bike 1",
  "vehicle_number": "DL-01-AB-1234",
  "vehicle_type": "2-wheeler",
  "status": "approved",
  "created_at": "2024-01-15T10:30:00",
  "wallet_id": 50,
  "total_credits": 150.5,
  "total_rupees": 120400.0
}
```

### Get Wallet (Vehicle-Specific)

```bash
GET /wallets/1 HTTP/1.1
Authorization: Bearer {token}
```

Response:
```json
{
  "id": 50,
  "vehicle_id": 1,
  "wallet_name": "Bike 1 (DL-01-AB-1234)",
  "total_credits": 150.5,
  "total_rupees": 120400.0,
  "created_at": "2024-01-15T10:31:00"
}
```

### Get Credit History (Vehicle-Specific)

```bash
GET /credits/1/history?skip=0&limit=10 HTTP/1.1
Authorization: Bearer {token}
```

Response:
```json
[
  {
    "id": 201,
    "vehicle_id": 1,
    "screenshot_id": 50,
    "km": 25.5,
    "credits": 1.632,
    "rupees": 1305.6,
    "created_at": "2024-01-20T09:30:00"
  },
  {
    "id": 200,
    "vehicle_id": 1,
    "screenshot_id": 49,
    "km": 30.0,
    "credits": 1.92,
    "rupees": 1536.0,
    "created_at": "2024-01-19T18:45:00"
  }
]
```

### Get Credit Summary

```bash
GET /credits/1/summary HTTP/1.1
Authorization: Bearer {token}
```

Response:
```json
{
  "vehicle_id": 1,
  "total_credits": 150.5,
  "total_rupees": 120400.0,
  "total_km": 4250.5,
  "transaction_count": 145
}
```

### Add Credit Entry

```bash
POST /credits/1/add HTTP/1.1
Authorization: Bearer {token}
Content-Type: application/json

{
  "vehicle_id": 1,
  "km": 25.5,
  "credits": 1.632,
  "rupees": 1305.6,
  "screenshot_id": 50
}
```

---

## Important Notes

### ✅ What's Implemented

- [x] Database relationships support multi-vehicle
- [x] Backend services with vehicle-scoped operations
- [x] API endpoints with `vehicle_id` parameter
- [x] User ownership verification on all endpoints
- [x] Frontend vehicle selector component
- [x] Vehicle switching with data persistence
- [x] Zustand stores for state management
- [x] React hooks for API calls
- [x] Dashboard updated with vehicle selection UI
- [x] Wallet separate per vehicle
- [x] Credits separate per vehicle
- [x] History isolated per vehicle

### 📋 Next Steps (If Needed)

1. **Add Admin Routes** for managing vehicles
   - `GET /admin/vehicles` - List all vehicles
   - `PATCH /vehicles/{id}/status` - Approve/Reject vehicle

2. **Add Payout System**
   - New model: `Payout` with `vehicle_id`
   - Route: `GET /payouts/{vehicle_id}`

3. **Add Screenshots Management**
   - Route: `POST /screenshots/upload` with `vehicle_id`
   - Route: `GET /screenshots/{vehicle_id}`

4. **Add Analytics**
   - Per-vehicle statistics
   - Comparison between vehicles

5. **Error Handling**
   - Toast notifications
   - Better error messages

### 🔒 Security Checklist

- ✅ All endpoints verify user_id from token
- ✅ All endpoints verify vehicle ownership
- ✅ Delete operations check user ownership
- ✅ Wallet locked to single vehicle (unique constraint)
- ✅ Credit history filtered by vehicle_id
- ✅ No cross-vehicle data leakage

---

## Testing

### Test Multi-Vehicle Workflow

```bash
# 1. Register Vehicle 1
curl -X POST http://localhost:8000/vehicles \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_name": "Bike",
    "vehicle_number": "DL-01-AB-1234",
    "vehicle_type": "2-wheeler"
  }'

# 2. Register Vehicle 2
curl -X POST http://localhost:8000/vehicles \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_name": "Scooter",
    "vehicle_number": "DL-01-CD-5678",
    "vehicle_type": "2-wheeler"
  }'

# 3. Get All Vehicles
curl http://localhost:8000/vehicles/my \
  -H "Authorization: Bearer $TOKEN"

# 4. Switch to Vehicle 1 and get credits
curl http://localhost:8000/credits/1/summary \
  -H "Authorization: Bearer $TOKEN"

# 5. Switch to Vehicle 2 and get credits
curl http://localhost:8000/credits/2/summary \
  -H "Authorization: Bearer $TOKEN"

# Verify: Different vehicles show independently!
```

---

## File Structure

```
Backend:
├── app/schemas/
│   ├── vehicle.py          ✅ NEW
│   ├── wallet.py           ✅ NEW
│   └── credit_history.py   ✅ NEW
├── app/services/
│   ├── vehicle_service.py  ✅ NEW
│   ├── wallet_service.py   ✅ NEW
│   └── credit_service.py   ✅ NEW
├── app/api/routes/
│   ├── vehicles.py         ✅ NEW
│   ├── wallets.py          ✅ NEW
│   └── credits.py          ✅ NEW
├── app/core/
│   ├── dependencies.py     ✅ NEW
│   └── security.py         ✅ UPDATED
└── main.py                 ✅ NEW

Frontend:
├── src/types/
│   ├── vehicle.ts          ✅ NEW
│   ├── wallet.ts           ✅ NEW
│   └── index.ts            ✅ NEW
├── src/store/
│   ├── vehicleStore.ts     ✅ NEW
│   ├── walletStore.ts      ✅ NEW
│   └── authStore.ts        ✅ NEW (renamed from credit)
├── src/hooks/
│   ├── useVehicle.ts       ✅ NEW
│   ├── useWallet.ts        ✅ NEW
│   └── useCredits.ts       ✅ NEW
├── src/components/dashboard/
│   ├── Navbar.tsx          ✅ NEW
│   ├── VehicleSelector.tsx ✅ NEW
│   ├── VehicleCard.tsx     ✅ NEW
│   ├── WalletCard.tsx      ✅ NEW
│   ├── CreditHistoryTable.tsx ✅ NEW
│   ├── ScreenshotUpload.tsx   ✅ NEW
│   └── Sidebar.tsx             ✅ NEW
└── src/app/dashboard/
    └── page.tsx            ✅ NEW
```

---

## Summary

🎉 **Multi-vehicle support is now fully implemented!**

- ✅ Each user can register multiple vehicles
- ✅ Each vehicle has separate wallet, credits, and history
- ✅ Vehicle selector (like PhonePe) at top of dashboard
- ✅ All data properly isolated per vehicle
- ✅ User ownership verified on all operations
- ✅ Persistent vehicle selection in localStorage
- ✅ All data automatically reloads when switching vehicles
