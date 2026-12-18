"""Server-rendered price chart. No interpolation or invented averages."""
from decimal import Decimal

def make_chart(observations):
    rows=sorted(observations,key=lambda r:(r.observed_on,r.pk))
    if not rows: return None
    low=min(r.low for r in rows)
    high=max(r.high for r in rows)
    span=high-low or max(abs(high)*Decimal("0.05"),Decimal("0.01"))
    if high==low:
        low=max(Decimal(0),low-span)
        high=high+span
    days=(rows[-1].observed_on-rows[0].observed_on).days
    def x(r):return round(50+700*(r.observed_on-rows[0].observed_on).days/days,2) if days else 400
    def y(value):return round(float(20+Decimal(180)*(high-value)/(high-low)),2)
    points=[dict(x=x(r),low=y(r.low),high=y(r.high),average=y(r.average) if r.average is not None else None,
                 date=r.observed_on.isoformat(),label=f"{r.observed_on.isoformat()}: {r.low}–{r.high}"+(f"; mean {r.average}" if r.average is not None else "")) for r in rows]
    ticks=[{"y":20+45*i,"value":(high-(high-low)*Decimal(i)/4).quantize(Decimal("0.01"))} for i in range(5)]
    return {"points":points,"ticks":ticks,"first":rows[0].observed_on,"last":rows[-1].observed_on,"count":len(rows)}
