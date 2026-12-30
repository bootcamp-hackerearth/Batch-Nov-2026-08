from abc import ABC, abstractmethod

import math



class Tenderhandler(ABC):
    def __init__(self, amount, refernce=None):
        self._amount=amount
        self._refernce=refernce
    
    @property
    def amount(self):
        return self._amount

    @abstractmethod
    def validate(self):
        pass

#inheritance 

class Cash_tender(Tenderhandler):
    def validate(self):
        print(f"cash tender validation{self.amount}")



class Card_tender(Tenderhandler):
    def validate(self):
        if not self._refernce:
            raise ValueError("for card payments reference number is required")
        print(f"card tender validation {self.amount}:refernce number {self._refernce}")

    
    
#encapsulation


class Till_checkout:
    def __init__(self, grand_total):
        self._grand_total=grand_total
        self._paid_amount=0


    @property
    def amount_due(self):
        return self._grand_total-self._paid_amount

    
    

    #polymorphism

    def accept_payment(self,tender):
        tender.validate()
        self._paid_amount+=tender.amount


def main():
    checkout=Till_checkout(25000)
    payment_methods=[Cash_tender(10000), Card_tender(5000, "duf-1233")]

    for p in payment_methods:
        checkout.accept_payment(p)
    
    print("remaining due: ", checkout.amount_due)


main()




