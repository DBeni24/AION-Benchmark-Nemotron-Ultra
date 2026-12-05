from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime


def summarize(rows, month, vat=0.27):
    if vat < 0:
        raise ValueError("vat must not be negative")
    
    try:
        target_year, target_month = map(int, month.split('-'))
        if not (1 <= target_month <= 12):
            raise ValueError
    except (ValueError, AttributeError):
        raise ValueError("invalid month format")
    
    if not rows:
        return {}
    
    seen_ids = set()
    provider_totals = {}
    
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("row must be a dict")
        
        required_keys = {'id', 'timestamp', 'provider', 'net_huf', 'status'}
        if not required_keys.issubset(row.keys()):
            raise ValueError("missing required keys")
        
        row_id = row['id']
        if row_id in seen_ids:
            continue
        seen_ids.add(row_id)
        
        status = row['status']
        if status not in ('success', 'failed'):
            continue
        
        try:
            ts = datetime.fromisoformat(row['timestamp'])
            if ts.year != target_year or ts.month != target_month:
                continue
        except (ValueError, TypeError):
            raise ValueError("invalid timestamp")
        
        try:
            net_huf = Decimal(str(row['net_huf']))
            if net_huf < 0:
                raise ValueError
        except (ValueError, TypeError, ArithmeticError):
            raise ValueError("invalid net_huf")
        
        provider = row['provider']
        if provider not in provider_totals:
            provider_totals[provider] = Decimal('0')
        provider_totals[provider] += net_huf
    
    vat_decimal = Decimal(str(vat))
    multiplier = Decimal('1') + vat_decimal
    quantizer = Decimal('0.01')
    
    result = {}
    for provider, total_net in provider_totals.items():
        gross = (total_net * multiplier).quantize(quantizer, rounding=ROUND_HALF_UP)
        result[provider] = gross
    
    return result