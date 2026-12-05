def with_return():
    events = []
    for chunk in ["Hel", "lo", " world"]:
        events.append(chunk)
    return events          # sab ban jaye tab ek saath milega

def with_yield():
    for chunk in ["Hel", "lo", " world"]:
        print("444444")
        yield chunk        # ek-ek karke turant milega
        print("333333")

for e in with_yield():
    print("000000")
    print(e)
    print("111111")
