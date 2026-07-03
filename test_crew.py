from crew import run_business_plan_crew
try:
    result = run_business_plan_crew("TestBiz", "Eco-friendly bags made of plant materials.")
    print("Success:", result)
except Exception as e:
    import traceback
    traceback.print_exc()
