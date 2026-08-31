import re

with open('frontend/src/components/ui/DS.js', 'r') as f:
    content = f.read()

# Update card to be more compact
old_card = """export const card = (extra = {}) => ({
  background: C.bg,
  border: `1px solid ${C.border}`,
  borderRadius: 18,
  padding: 32,
  fontFamily: FONT,
  ...extra
});"""
new_card = """export const card = (extra = {}) => ({
  background: C.bg,
  border: `1px solid ${C.border}`,
  borderRadius: 12,
  padding: 24,
  fontFamily: FONT,
  transition: "all 0.2s ease",
  ...extra
});"""
content = content.replace(old_card, new_card)

with open('frontend/src/components/ui/DS.js', 'w') as f:
    f.write(content)
