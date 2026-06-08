from aiogram.fsm.state import State, StatesGroup


class OrderState(StatesGroup):
    waiting_brief = State()
    waiting_deadline = State()
    waiting_phone = State()
    confirm = State()


class AdminPriceState(StatesGroup):
    waiting_price = State()


class AdminDeliverState(StatesGroup):
    waiting_file = State()


class AdminPaymentState(StatesGroup):
    waiting_confirmation = State()
