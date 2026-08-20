from rag import retrieve

results = retrieve("Fuqarolar qonun oldida tengmi?", k=4)
for r in results:
    print(f"{r['modda']}-modda | distance={r['distance']:.4f}")
    print(f"   {r['matn'][:80]}...")
    print()