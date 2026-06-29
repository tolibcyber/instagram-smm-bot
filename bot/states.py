from aiogram.fsm.state import State, StatesGroup


class OrderStates(StatesGroup):
    waiting_instagram = State()
    confirm_order = State()


class AdminStates(StatesGroup):
    edit_service_title = State()
    edit_service_description = State()
    edit_service_min_qty = State()
    edit_service_bonus = State()
    edit_tier_quantity = State()
    edit_tier_price = State()
    edit_tier_label = State()
    add_tier_quantity = State()
    add_tier_price = State()
    edit_daily_bonus = State()
    add_user_balance = State()
    search_user = State()
    broadcast_message = State()
