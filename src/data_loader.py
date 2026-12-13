from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / 'data'


def load_data(data_dir=DATA_DIR):
    """Load generated project CSVs and validate expected columns."""
    customers = pd.read_csv(data_dir / 'customers.csv', parse_dates=['signup_date'])
    events = pd.read_csv(data_dir / 'events.csv', parse_dates=['event_time'])
    orders = pd.read_csv(data_dir / 'orders.csv', parse_dates=['order_date'])
    items = pd.read_csv(data_dir / 'order_items.csv')
    required = {'customer_id', 'signup_date', 'channel'}
    if not required.issubset(customers.columns):
        raise ValueError(f'customers.csv missing columns: {required - set(customers.columns)}')
    if not {'session_id', 'event_type', 'event_time'}.issubset(events.columns):
        raise ValueError('events.csv has an invalid schema')
    return customers, events, orders, items
