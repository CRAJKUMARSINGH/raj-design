"""Independent preliminary engineering functions. SI units; not certified design."""
from decimal import Decimal, ROUND_HALF_UP, ROUND_UP
from math import cos,radians,isfinite

def geometry(n,span,width,pier,skew,hfl,deck):
    if not all(isfinite(x) for x in (n, span, width, pier, skew, hfl, deck)):
        raise ValueError('Geometry values must be finite')
    if n<1 or isinstance(n, bool) or int(n)!=n or min(span,width,pier)<=0 or not abs(skew)<60:
        raise ValueError('Use whole positive span counts, positive dimensions and skew below 60 degrees')
    c=cos(radians(skew)); clear=span*c-pier
    if clear<=0: raise ValueError('Nonpositive normal opening')
    return dict(length=n*span,piers=int(n)-1,normal_clear_span=clear,skew_support_length=width/c,deck_area=n*span*width,deck_above_hfl=deck-hfl)

def footing(P,B,L,Mx,My,sbc):
    if not all(isfinite(x) for x in (P,B,L,Mx,My,sbc)) or min(P,B,L,sbc)<=0:
        raise ValueError('Finite loads and positive compression, dimensions and SBC required')
    q=P/(B*L); dx=6*My/(L*B*B); dy=6*Mx/(B*L*L)
    corners=[q+i*dx+j*dy for i in (-1,1) for j in (-1,1)]
    full_contact = min(corners) >= 0
    return dict(q_min=min(corners),q_max=max(corners),full_contact=full_contact,
                within_sbc=max(corners)<=sbc if full_contact else None,
                model='linear full-contact trial; invalid for uplift')

def abutment(P,B,Mv,Mh,H,mu,sbc):
    if min(P,B,H,Mh,sbc)<=0 or mu<0: raise ValueError('Invalid loads')
    x=(Mv-Mh)/P; e=B/2-x
    return dict(resultant=x,eccentricity=e,overturning=Mv/Mh,sliding=mu*P/H,**footing(P,B,1,0,P*e,sbc))


def som_abutment_bearing(vertical_kn, width_m, resisting_knm, overturning_knm):
    """Legacy 1 m strip, SOM STABILITY CHECK ABUTMENT E82, G85, F100 and F101."""
    inputs = (vertical_kn, width_m, resisting_knm, overturning_knm)
    if not all(isfinite(x) for x in inputs) or min(vertical_kn, width_m) <= 0:
        raise ValueError("Finite loads, positive compression and footing width required.")
    load, width, resisting, overturning = map(lambda value: Decimal(str(value)), inputs)
    cent = Decimal("0.01")
    resultant = ((resisting - overturning) / load).quantize(cent, rounding=ROUND_HALF_UP)
    eccentricity = (width / 2 - resultant).quantize(cent, rounding=ROUND_UP)
    stress = load / width
    pressures = [(stress * (1 + sign * eccentricity * 6 / width)).quantize(
        cent, rounding=ROUND_UP) for sign in (1, -1)]
    return {"resultant_m": float(resultant), "eccentricity_m": float(eccentricity),
            "positive_edge_kpa": float(pressures[0]), "negative_edge_kpa": float(pressures[1])}

def quantities(g,thickness,rate):
    if not all(isfinite(x) for x in (thickness, rate)) or thickness<=0 or rate<0:
        raise ValueError('Use a positive thickness and a nonnegative rate')
    v=g['deck_area']*thickness
    return dict(deck_concrete_m3=v,deck_concrete_cost=v*rate if rate else None,
                scope='Deck slab concrete only')
