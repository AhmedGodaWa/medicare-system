from abc import ABC, abstractmethod


# 1. FACTORY PATTERN: Creates appointment configurations by visit type
class AppointmentSpec:
    def __init__(self, visit_type: str, duration_mins: int, fee_multiplier: float):
        self.visit_type = visit_type
        self.duration_mins = duration_mins
        self.fee_multiplier = fee_multiplier


class AppointmentFactory:
    @staticmethod
    def create_spec(visit_type: str) -> AppointmentSpec:
        v = visit_type.strip().lower()
        if v == "emergency":
            return AppointmentSpec("Emergency", duration_mins=45, fee_multiplier=1.5)
        if v == "followup":
            return AppointmentSpec("FollowUp", duration_mins=15, fee_multiplier=0.5)
        return AppointmentSpec("Regular", duration_mins=30, fee_multiplier=1.0)


# 2. STRATEGY PATTERN: Calculates final consultation fee
class BillingStrategy(ABC):
    @abstractmethod
    def calculate(self, base_amount: float) -> float:
        pass


class StandardBilling(BillingStrategy):
    def calculate(self, base_amount: float) -> float:
        return round(base_amount, 2)


class InsuranceBilling(BillingStrategy):
    def calculate(self, base_amount: float) -> float:
        return round(base_amount * 0.70, 2)


class FreeFollowUpBilling(BillingStrategy):
    def calculate(self, base_amount: float) -> float:
        return 0.0


class BillingContext:
    STRATEGIES = {
        "standard": StandardBilling(),
        "insurance": InsuranceBilling(),
        "free_followup": FreeFollowUpBilling(),
    }

    @classmethod
    def get_strategy(cls, billing_type: str) -> BillingStrategy:
        return cls.STRATEGIES.get(billing_type.strip().lower(), StandardBilling())


# 3. OBSERVER PATTERN: Event-driven notifications on appointment changes
class Observer(ABC):
    @abstractmethod
    def update(self, user_id: int, message: str):
        pass


class DatabaseNotificationObserver(Observer):
    def __init__(self, notification_repo):
        self.notification_repo = notification_repo

    def update(self, user_id: int, message: str):
        self.notification_repo.create(user_id, message)


class AppointmentEventSubject:
    def __init__(self):
        self._observers = []

    def attach(self, observer: Observer):
        self._observers.append(observer)

    def notify(self, user_id: int, message: str):
        for obs in self._observers:
            obs.update(user_id, message)
