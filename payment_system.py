from abc import ABC, abstractmethod
from typing import Dict, Type


# ---------- Task 1: Payment methods ----------

class PaymentMethod(ABC):
    @abstractmethod
    def get_details(self) -> str:
        pass

    @abstractmethod
    def pay(self, amount: float) -> bool:
        pass


class RazorpayCardPayment(PaymentMethod):
    def __init__(self, card_number, **kwargs):
        if not str(card_number).isdigit() or len(str(card_number)) != 16:
            raise ValueError("Card number must be 16 digits")
        self.card_number = str(card_number)

    def get_details(self):
        return "Razorpay card ending in " + self.card_number[-4:]

    def pay(self, amount):
        print("Paying", amount, "using", self.get_details())
        return True


class RazorpayUPIPayment(PaymentMethod):
    def __init__(self, upi_id, **kwargs):
        if "@" not in upi_id:
            raise ValueError("UPI id must contain @")
        self.upi_id = upi_id

    def get_details(self):
        return "Razorpay UPI " + self.upi_id

    def pay(self, amount):
        print("Paying", amount, "using", self.get_details())
        return True


class StripeCardPayment(PaymentMethod):
    def __init__(self, card_number, **kwargs):
        if not str(card_number).isdigit() or len(str(card_number)) != 16:
            raise ValueError("Card number must be 16 digits")
        self.card_number = str(card_number)

    def get_details(self):
        return "Stripe card ending in " + self.card_number[-4:]

    def pay(self, amount):
        print("Paying", amount, "using", self.get_details())
        return True


class StripeUPIPayment(PaymentMethod):
    def __init__(self, upi_id, **kwargs):
        if "@" not in upi_id:
            raise ValueError("UPI id must contain @")
        self.upi_id = upi_id

    def get_details(self):
        return "Stripe UPI " + self.upi_id

    def pay(self, amount):
        print("Paying", amount, "using", self.get_details())
        return True


# ---------- Task 2: Payment method factories ----------

class FactoryPaymentMethod(ABC):
    factory: Dict[str, Type[PaymentMethod]] = {}

    @classmethod
    def get_payment_object(cls, method_type: str, **kwargs) -> PaymentMethod:
        if method_type not in cls.factory:
            raise ValueError("Invalid payment method: " + method_type)
        return cls.factory[method_type](**kwargs)


class RazorpayFactory(FactoryPaymentMethod):
    factory = {
        "card": RazorpayCardPayment,
        "upi": RazorpayUPIPayment,
    }


class StripeFactory(FactoryPaymentMethod):
    factory = {
        "card": StripeCardPayment,
        "upi": StripeUPIPayment,
    }


# ---------- Task 3: Aggregators ----------

class Aggregator(ABC):
    name: str
    payment_factory = None  # set in the child classes

    def call_get_payment_object(self, method_type: str, amount: float, **kwargs) -> bool:
        # the factory makes the object, we just call pay on it
        payment = self.payment_factory.get_payment_object(method_type, **kwargs)
        return payment.pay(amount)


class RazorpayAggregator(Aggregator):
    payment_factory = RazorpayFactory

    def __init__(self):
        self.name = "Razorpay"
        self.processing_fee = 2.0


class StripeAggregator(Aggregator):
    payment_factory = StripeFactory

    def __init__(self):
        self.name = "Stripe"
        self.processing_fee = 2.9


# ---------- Task 4: Aggregator factory ----------

class AggregatorFactory:
    factory = {
        "stripe": StripeAggregator,
        "razorpay": RazorpayAggregator,
    }

    @classmethod
    def get_aggregator_object(cls, aggregator_name: str) -> Aggregator:
        if aggregator_name not in cls.factory:
            raise ValueError("Invalid aggregator: " + aggregator_name)
        return cls.factory[aggregator_name]()

    # so a new gateway (like PayPal) can be added without touching this class
    @classmethod
    def register(cls, name, aggregator_class):
        cls.factory[name] = aggregator_class


# ---------- Task 5: Main program ----------

def main():
    print("---- Payment Processing ----")

    aggregator_name = input("Select aggregator (stripe / razorpay): ").strip().lower()
    try:
        aggregator = AggregatorFactory.get_aggregator_object(aggregator_name)
    except ValueError as e:
        print("Error:", e)
        return

    method = input("Select method (card / upi): ").strip().lower()
    if method not in aggregator.payment_factory.factory:
        print("Error: invalid method", method)
        return

    if method == "card":
        details = {"card_number": input("Enter card number: ").strip()}
    else:
        details = {"upi_id": input("Enter UPI ID: ").strip()}

    try:
        amount = float(input("Enter amount: "))
        if amount <= 0:
            print("Error: amount must be more than 0")
            return
    except ValueError:
        print("Error: amount must be a number")
        return

    try:
        success = aggregator.call_get_payment_object(method, amount, **details)
    except ValueError as e:
        print("Error:", e)
        return

    if success:
        fee = amount * aggregator.processing_fee / 100
        print("Payment successful! Processing fee:", round(fee, 2))
    else:
        print("Payment failed")


if __name__ == "__main__":
    main()
