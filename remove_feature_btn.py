import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

# Replace the button block
old_btn = """          <button
            onClick={handleSeedMock}
            disabled={loadingSeed}
            style={btn(C.black, "white", { fontSize: 14, width: "100%" })}
          >
            Open {feat.title} →
          </button>"""
content = content.replace(old_btn, "")

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
