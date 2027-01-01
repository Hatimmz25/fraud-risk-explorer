from pathlib import Path
from streamlit.testing.v1 import AppTest

app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60).run()
assert not app.exception and len(app.metric) == 2
first = float(app.metric[0].value.rstrip("%"))
app.number_input[1].set_value(950.0)
app.checkbox[0].check()
app.slider[0].set_value(8).run()
assert not app.exception and float(app.metric[0].value.rstrip("%")) > first
app.number_input[1].set_value(1200.0).run()
assert app.warning and not app.metric and not app.exception
print("Three scenarios passed")
