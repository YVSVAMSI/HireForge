import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

# Reduce large paddings globally in Home.js
content = content.replace('padding: "100px 24px"', 'padding: "64px 24px"')
content = content.replace('padding: "80px 24px 60px"', 'padding: "48px 24px 40px"')
content = content.replace('padding: "100px 0"', 'padding: "64px 0"')
content = content.replace('margin: "0 auto 100px"', 'margin: "0 auto 64px"')
content = content.replace('padding: "72px 40px"', 'padding: "48px 32px"')
content = content.replace('marginBottom: 48', 'marginBottom: 32')
content = content.replace('marginBottom: 40', 'marginBottom: 24')
content = content.replace('gap: 48', 'gap: 32')
content = content.replace('gap: 40', 'gap: 24')

# Update FeatureCard to be more compact
old_feature_card = """function FeatureCard({ feat, handleSeedMock, loadingSeed }) {
  return (
    <div style={{ ...card(), height: "100%", display: "flex", flexDirection: "column", transition: "all 0.3s", cursor: "pointer" }}
      onMouseEnter={e => { e.currentTarget.style.transform = "translateY(-4px)"; e.currentTarget.style.borderColor = C.cyan; e.currentTarget.style.boxShadow = "0 12px 32px rgba(0,0,0,0.06)"; }}
      onMouseLeave={e => { e.currentTarget.style.transform = "none"; e.currentTarget.style.borderColor = C.border; e.currentTarget.style.boxShadow = "none"; }}
      onClick={handleSeedMock}
    >
      <div style={{ fontSize: 24, fontWeight: 800, color: C.black, marginBottom: 8, fontFamily: FONT }}>{feat.stats ? `${feat.stats[0].v}%` : feat.title}</div>
      <div style={{ fontSize: 16, fontWeight: 700, color: C.black, marginBottom: 12, fontFamily: FONT }}>{feat.title}</div>
      <p style={{ fontSize: 14, color: C.dark, lineHeight: 1.6, flex: 1, fontFamily: FONT }}>{feat.desc}</p>
    </div>
  );
}"""

new_feature_card = """function FeatureCard({ feat, handleSeedMock, loadingSeed }) {
  return (
    <div style={{ ...card({ padding: 24 }), height: "100%", display: "flex", flexDirection: "column", transition: "all 0.2s ease", cursor: "pointer" }}
      onMouseEnter={e => { e.currentTarget.style.transform = "translateY(-2px)"; e.currentTarget.style.borderColor = C.cyan; e.currentTarget.style.boxShadow = "0 8px 24px rgba(0,0,0,0.04)"; }}
      onMouseLeave={e => { e.currentTarget.style.transform = "none"; e.currentTarget.style.borderColor = C.border; e.currentTarget.style.boxShadow = "none"; }}
      onClick={handleSeedMock}
    >
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 12 }}>
        <div style={{ fontSize: 16, fontWeight: 700, color: C.black, fontFamily: FONT }}>{feat.title}</div>
        {feat.stats && <div style={{ fontSize: 18, fontWeight: 800, color: C.cyan, fontFamily: FONT }}>{feat.stats[0].v}%</div>}
      </div>
      <p style={{ fontSize: 14, color: C.dark, lineHeight: 1.5, flex: 1, fontFamily: FONT, margin: 0 }}>{feat.desc}</p>
    </div>
  );
}"""
content = content.replace(old_feature_card, new_feature_card)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
