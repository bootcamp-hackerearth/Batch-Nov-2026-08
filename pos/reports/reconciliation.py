# End-of-day reconciliation (F-08).


def reconcile(till_id, business_date, sales_total, refunds_total,
              tenders_total, change_given):
    """Compare what should have come in with what was actually tendered."""
    expected = sales_total - refunds_total
    actual = tenders_total - change_given
    difference = expected - actual

    exceptions = []
    if difference != 0:
        exceptions.append({"till_id": till_id,
                           "business_date": business_date,
                           "difference": difference})

    return {"difference": difference, "exceptions": exceptions}