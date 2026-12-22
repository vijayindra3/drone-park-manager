"""A prepaid card for paying at the park."""


class Card:
    """
    A prepaid card for the drone park
    Credit stays between 0 and max credit.
    """

    # class variable - shared by ALL card objects, not just one
    numCards = 0

    def __init__(self, amount_paid, max_credit):
        """
        Creates a new card.
        amount_paid is what they paid
        max_credit is most it can hold.
        """
        # every new card increases the total count by 1
        Card.numCards += 1

        # store the maximum credit limit
        self.maxCredit = max_credit

        # set starting credit - but cap it at maxCredit
        # (if they paid more than the card can hold, we cap it)
        if amount_paid > max_credit:
            self._credit = max_credit
        else:
            self._credit = amount_paid

    def __str__(self):
        """
        Shows the card's credit and limit when printed.
        """
        return (
            f"Card | Credit: £{self._credit:.2f} | "
            f"Max: £{self.maxCredit:.2f} | "
            f"Total cards issued: {Card.numCards}"
        )



    @property
    def credit(self):
        """
        Returns the current credit.
        """
        return self._credit

    @credit.setter
    def credit(self, new_value):
        """
        Checks the value, if value is is valid before saving it.
        """
        if new_value < 0:
            # credit can't go below 0
            self._credit = 0
        elif new_value > self.maxCredit:
            # credit can't go above the maximum
            self._credit = self.maxCredit
        else:
            # value is fine, save it
            self._credit = new_value

    def topup(self, amount):
        """
        Adds money to the card.
        Amount must be positive.
        """
        if amount <= 0:
            print("Top-up amount must be positive. Nothing added.")
            return

        # using self.credit (not self._credit) means the setter runs
        # and caps the result if it goes over maxCredit
        self.credit = self._credit + amount

    def pay(self, amount):
        """
       Pays from the card.
       Return true if successful
       false if not enough credit
        """
        if amount <= 0:
            print("Payment amount must be positive.")
            return False

        # check there's enough credit
        if self._credit >= amount:
            self.credit = self._credit - amount   # deduct it
            return True
        else:
            return False   # not enough - don't change anything


def tester():
    """
   Tests the card class
    """
    # reset counter so tests give consistent output
    Card.numCards = 0

    print("=" * 50)
    print("Testing Card class")
    print("=" * 50)

    # create a card with £20 credit, max £50
    card1 = Card(20.0, 50.0)
    print("\nCard 1 created:")
    print(card1)

    # create a card where they paid more than the max (should cap at £30)
    card2 = Card(100.0, 30.0)
    print("\nCard 2 (paid £100 but max is £30):")
    print(card2)

    # test top-up
    print("\nTopping up card1 by £15...")
    card1.topup(15.0)
    print(card1)   # should show £35

    print("\nTopping up card1 by £100 (will hit the £50 cap)...")
    card1.topup(100.0)
    print(card1)   # should show £50

    # test paying
    print("\nPaying £12.50 from card1...")
    success = card1.pay(12.50)
    print(f"  Payment worked? {success}")
    print(card1)   # should show £37.50

    print("\nTrying to pay £999 (not enough credit)...")
    success2 = card1.pay(999.0)
    print(f"  Payment worked? {success2}")   # should be False
    print(card1)   # credit unchanged

    print("\nAll tests done!")

if __name__ == "__main__":
    tester()
