# Import all models here so SQLAlchemy registers them before init_db runs
from app.models.user          import User, UserRole          # noqa: F401
from app.models.vehicle       import Vehicle, VehicleType, VehicleStatus  # noqa: F401
from app.models.screenshot    import Screenshot              # noqa: F401
from app.models.wallet        import Wallet                  # noqa: F401
from app.models.credit_history import CreditHistory          # noqa: F401
from app.models.admin_action  import AdminAction, AdminActionType  # noqa: F401
from app.models.registration  import VehicleRegistration, RegistrationStatus  # noqa: F401
from app.models.payout        import Payout, PayoutStatus    # noqa: F401
