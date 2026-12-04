# Utilix: judge FAQ

**Is this real AI?**  
The core checks are deterministic rules and historical comparisons. When available, a local Isolation Forest score is supporting evidence. Explanations use the decision knowledge files, and Ask Utilix retrieves from the local knowledge repository. An optional hosted language model can rewrite text when a user enables it and configures a provider key. It is not required for the demo.

**Can Utilix approve or bill a reading by itself?**  
No. A person accepts, edits, or rejects each recommendation. The billing gate stays closed while any exception is Pending. Held or escalated readings remain excluded from billing.

**Is any real customer or utility data used?**  
No. All customers, meters, readings, zones, and tariffs in this competition prototype are synthetic and generated with a fixed seed.

**What does the anomaly score mean?**  
It is a supporting signal for unusual patterns, not a probability that a customer is wrong and not a decision. Reviewers see the reading history, reason, estimated impact, and next step before recording a choice.

**Why use rules instead of deep learning?**  
The simulator has a small, explainable dataset. Operations reviewers need clear reasons and auditable actions; a complex model would add little value here.

**Does the demo need internet or an API key?**  
No. Streamlit, the rule engine, simulated data, templates, and knowledge search run locally. A provider key only enables optional language rewriting. Prepare the Python environment before going offline.

**How could it be extended?**  
A future pilot could connect validated inputs, field re-reads, and billing systems through approved interfaces, then add rules and knowledge for more exception types. This prototype does not connect to real systems.

**Have time or billing savings been proven?**  
No. The trainee reviews the same 40 synthetic readings twice. We record the trainee’s time and selections in each round and compare the detector’s own flags with the planted faults separately. Seeing the sample twice can affect the result. A real pilot would need agreed baselines and measured outcomes.

**What happens when a reading looks like a rollover?**  
Utilix labels the pattern, calculates corrected units using the meter register limit, and recommends a review action. A person still confirms the decision.
