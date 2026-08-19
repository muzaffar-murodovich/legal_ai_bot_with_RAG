from rag import retrieve

results = retrieve("Erkak va ayol teng huquqlimi?", k=4)
for r in results:
    print(f"{r['modda']}-modda | distance={r['distance']:.4f}")
    print(f"   {r['matn'][:80]}...")
    print()