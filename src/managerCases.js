/**
 * Digital Operations Manager practice cases. Every account, reading and policy
 * below is fictional; confirm real-world permissions with a utility professional.
 *
 * Case shape: {id, title, category, duration, summary, account, alert,
 *   evidence:[{id,label,value,meaning}], investigation:[{target,instruction}],
 *   question, hint, options:[{id,label,recommended,status,feedback,customerImpact,
 *   businessImpact,nextStep}], lesson, knowledgeTopic, source:{label,url}, math?}.
 * Render each case's own evidence; these records are not the sample fixtures in
 * UtilitySoftware and must not be submitted as the pre-existing spike/missing case.
 */
export const managerCases = [
  {
    id: 'usage-spike-first-review', title: 'The surprising usage spike', category: 'High usage', duration: '8–10 min',
    summary: 'A customer’s newest electricity usage is far above their usual level. Decide what evidence to check before billing.',
    account: { id:'ACC-1001', meter:'MTR-1001', customerType:'Residential', period:'Nov 2026' },
    alert: '744 kWh reported against a 240 kWh recent average; cause unknown.',
    evidence: [
      {id:'previous',label:'Previous register',value:'8,100 kWh',meaning:'The earlier cumulative total for this meter.'},
      {id:'current',label:'Current register',value:'8,844 kWh',meaning:'The newly received cumulative total; verify it belongs to this meter.'},
      {id:'usage',label:'Calculated usage',value:'744 kWh',meaning:'8,844 − 8,100 = 744 kWh for this period.'},
      {id:'average',label:'Recent average',value:'240 kWh',meaning:'The comparison baseline; high use can be genuine or indicate an issue.'}
    ],
    investigation: [{target:'alert',instruction:'Open the high-usage exception.'},{target:'current',instruction:'Check the new and previous meter register values.'},{target:'average',instruction:'Compare this period with the account’s historical average.'}],
    question:'What should you do first?', hint:'A flag is not a diagnosis. What can you verify before changing or accepting a reading?',
    options: [
      {id:'compare',label:'Compare the meter, dates, readings and history; hold while investigating',recommended:true,status:'Held for review',feedback:'Start with the evidence. A change in equipment or operating hours can be real, but neither is confirmed here.',customerImpact:'A bill may be delayed while the team verifies the value.',businessImpact:'The utility spends time on review now and reduces the risk of an incorrect bill or later correction.',nextStep:'Check the account context and request a re-read only if existing evidence remains insufficient.'},
      {id:'theft',label:'Conclude the customer committed theft',recommended:false,status:'Unsupported allegation',feedback:'A spike alone does not establish theft. Do not treat an unverified cause as fact.',customerImpact:'An unsupported allegation can damage trust and prompt a complaint.',businessImpact:'Staff may investigate the wrong cause while billing remains unresolved.',nextStep:'Return to the meter, dates and usage history; collect evidence before deciding.'},
      {id:'replace-average',label:'Replace the reading with the historical average immediately',recommended:false,status:'Unverified change',feedback:'An average is a comparison, not proof the received value is wrong.',customerImpact:'If the high use is genuine, an understated bill can lead to a catch-up charge.',businessImpact:'Incorrect billing can delay revenue and create correction work.',nextStep:'Preserve the original reading and verify the evidence before any authorized edit.'}
    ],
    lesson:'Explain how a high-use comparison leads to an investigation, not a confirmed cause.', knowledgeTopic:'high_usage',
    source:{label:'Oracle: review high/low readings',url:'https://docs.oracle.com/en/industries/energy-water/customer-care-billing/24c/ccbcs-user-guides/Topics/C1_BP03MeterRead_Review_High_Low.html'},
    math:{kind:'difference',previous:8100,current:8844,usage:744}
  },
  {
    id:'missing-reading',title:'The reading that never arrived',category:'Missing reading',duration:'7–9 min',
    summary:'A smart meter’s expected reading is absent on billing day.',
    account:{id:'ACC-1024',meter:'MTR-1024',customerType:'Residential',period:'Nov 2026'},
    alert:'No current reading was received. The cause is not yet known.',
    evidence:[
      {id:'previous',label:'Previous register',value:'5,460 kWh',meaning:'The last known cumulative meter value.'},
      {id:'current',label:'Current reading',value:'Not received',meaning:'There is no new reading to subtract from the previous value.'},
      {id:'average',label:'Historical average',value:'195 kWh',meaning:'A comparison, not the actual missing usage.'},
      {id:'status',label:'Billing readiness',value:'Awaiting review',meaning:'In this fictional utility, unresolved missing readings remain out of the billing run.'}
    ],
    investigation:[{target:'alert',instruction:'Open the missing-reading alert.'},{target:'current',instruction:'Confirm the current value is absent, not a zero reading.'},{target:'status',instruction:'Check how the training billing gate treats this unresolved account.'}],
    question:'What is the strongest next action?',hint:'Think about the difference between no data and a verified zero-use reading.',
    options:[
      {id:'investigate',label:'Check the collection source and arrange a re-read if needed',recommended:true,status:'Held pending evidence',feedback:'A missing value requires follow-up. Check the collection or communication path and request a re-read if appropriate.',customerImpact:'The customer may receive a later bill, but the charge is not based on an assumed zero.',businessImpact:'Recovery work is needed; delayed billing can delay revenue.',nextStep:'Use an estimate only when the fictional policy and approval process permit it, and reconcile it later.'},
      {id:'zero',label:'Enter zero usage and issue the bill',recommended:false,status:'Zero assumed without evidence',feedback:'No reading arrived, so zero usage has not been established.',customerImpact:'An understated bill could be followed by a larger catch-up charge.',businessImpact:'The utility may underbill now and need correction work later.',nextStep:'Recover or verify the reading and keep it distinct from a received zero-use reading.'},
      {id:'theft',label:'Mark the account as theft',recommended:false,status:'Cause unconfirmed',feedback:'A missing value is not evidence of theft.',customerImpact:'An unsupported accusation can damage trust.',businessImpact:'Investigators may be diverted from finding a collection issue.',nextStep:'Check the meter, source and communications before considering causes.'}
    ],lesson:'Differentiate a missing measurement from measured zero usage and explain the billing impact.',knowledgeTopic:'missing_zero',
    source:{label:'Bynry: validation, estimation and editing',url:'https://www.bynry.com/learn/what-is-vee-in-meter-data-management'}
  },
  {
    id:'verified-zero',title:'A vacant property reports zero',category:'Zero usage',duration:'6–8 min',
    summary:'A valid meter reading did arrive, but the register did not move.',
    account:{id:'ACC-1032',meter:'MTR-1032',customerType:'Residential',period:'Nov 2026'},
    alert:'Zero usage detected; the system asks for review.',
    evidence:[
      {id:'previous',label:'Previous register',value:'12,400 kWh',meaning:'Previous cumulative meter total.'},
      {id:'current',label:'Current register',value:'12,400 kWh',meaning:'A received and field-confirmed reading; usage calculates to zero.'},
      {id:'usage',label:'Usage',value:'0 kWh',meaning:'12,400 − 12,400 = 0 kWh.'},
      {id:'account',label:'Account note',value:'Property vacant; meter check confirms register',meaning:'For this fictional case, staff verified the vacancy and reading.'}
    ],
    investigation:[{target:'alert',instruction:'Open the zero-usage item.'},{target:'current',instruction:'Compare the received reading with the earlier register.'},{target:'account',instruction:'Review the verified vacancy and field-check note.'}],
    question:'What decision is supported by this evidence?',hint:'The reading arrived, and the case supplies evidence explaining the zero.',
    options:[
      {id:'accept',label:'Record the evidence and accept the verified zero under the training policy',recommended:true,status:'Verified for billing',feedback:'The reading and property status were checked; a zero result is not automatically an error.',customerImpact:'The customer can receive a bill based on the verified reading, subject to applicable fixed charges.',businessImpact:'The team avoids an unnecessary re-read and records why the exception was resolved.',nextStep:'Record the evidence and pass the eligible reading to billing.'},
      {id:'estimate',label:'Replace the zero with average usage without checking policy',recommended:false,status:'Unsupported estimate',feedback:'An average is not a substitute for a confirmed reading when the example’s evidence supports zero.',customerImpact:'The customer could be overcharged.',businessImpact:'The utility could need to correct the bill and handle a complaint.',nextStep:'Return to the field confirmation and account note.'},
      {id:'missing',label:'Mark the reading as missing',recommended:false,status:'Incorrect data status',feedback:'The reading arrived; its value was verified. Missing and zero are different.',customerImpact:'The bill may be unnecessarily delayed.',businessImpact:'Staff may spend time collecting a value they already have.',nextStep:'Use the received value and keep a record of the check.'}
    ],lesson:'Zero usage can be legitimate when a received reading and context support it.',knowledgeTopic:'missing_zero',
    source:{label:'Bynry: validation, estimation and editing',url:'https://www.bynry.com/learn/what-is-vee-in-meter-data-management'},math:{kind:'difference',previous:12400,current:12400,usage:0}
  },
  {
    id:'confirmed-rollover',title:'The register rolled over',category:'Negative difference',duration:'8–10 min',
    summary:'A meter’s current register is lower than the previous reading.',
    account:{id:'ACC-1044',meter:'MTR-1044',customerType:'Residential',period:'Nov 2026'},
    alert:'Simple subtraction is negative; the verified register maximum is 99,999.',
    evidence:[
      {id:'previous',label:'Previous register',value:'99,880 kWh',meaning:'The previous value was close to the verified register maximum.'},
      {id:'current',label:'Current register',value:'95 kWh',meaning:'The later verified value is close to zero.'},
      {id:'meter',label:'Verified register range',value:'0–99,999 kWh',meaning:'The field check confirms this meter rolled over; no replacement is recorded.'},
      {id:'usage',label:'Rollover calculation',value:'215 kWh',meaning:'(100,000 − 99,880) + 95 = 215 kWh.'}
    ],
    investigation:[{target:'alert',instruction:'Open the negative-difference exception.'},{target:'previous',instruction:'Inspect both register values.'},{target:'meter',instruction:'Check the verified register maximum and the field result.'}],
    question:'What should the authorized reviewer do?',hint:'Use the confirmed maximum and account for the register restarting at zero.',
    options:[
      {id:'rollover',label:'Record the confirmed rollover and use 215 kWh',recommended:true,status:'Rollover verified',feedback:'The verified register range and readings support the rollover calculation.',customerImpact:'The customer can be billed for calculated consumption rather than a negative value.',businessImpact:'The utility avoids a faulty charge and documents why the calculation changed.',nextStep:'Record the calculation and field evidence; send eligible usage to billing.'},
      {id:'negative',label:'Send −99,785 kWh to billing',recommended:false,status:'Invalid usage proposed',feedback:'Simple subtraction ignores the confirmed rollover and produces an invalid negative result for this example.',customerImpact:'The customer could receive a nonsensical or incorrect bill.',businessImpact:'The utility faces corrections and loss of confidence in its billing data.',nextStep:'Apply the confirmed rollover calculation.'},
      {id:'guess',label:'Discard the records and use a guess',recommended:false,status:'Unsupported estimate',feedback:'The case provides enough verified information to calculate the usage.',customerImpact:'A guess may understate or overstate the bill.',businessImpact:'The team loses traceability and may need to re-bill.',nextStep:'Preserve the original values and document the calculation.'}
    ],lesson:'Verify rollover before using the register maximum in a calculation.',knowledgeTopic:'negative',
    source:{label:'Oracle: review high/low readings',url:'https://docs.oracle.com/en/industries/energy-water/customer-care-billing/24c/ccbcs-user-guides/Topics/C1_BP03MeterRead_Review_High_Low.html'},
    math:{kind:'rollover',previous:99880,current:95,maximum:99999,usage:215}
  },
  {
    id:'meter-replacement',title:'A meter was replaced mid-cycle',category:'Meter replacement',duration:'9–11 min',
    summary:'A new meter has a smaller register value than the old one.',
    account:{id:'ACC-1056',meter:'MTR-OLD / MTR-NEW',customerType:'Commercial',period:'Nov 2026'},
    alert:'Readings span two different meters; normal subtraction would be misleading.',
    evidence:[
      {id:'previous',label:'Old meter previous / final',value:'45,600 / 45,720 kWh',meaning:'The old meter recorded 120 kWh before removal.'},
      {id:'meter',label:'Replacement order',value:'Completed and approved',meaning:'The record confirms meter identities and the changeover readings.'},
      {id:'current',label:'New meter opening / current',value:'100 / 180 kWh',meaning:'The new meter recorded 80 kWh after installation.'},
      {id:'usage',label:'Combined consumption',value:'200 kWh',meaning:'Old meter 120 kWh + new meter 80 kWh = 200 kWh.'}
    ],
    investigation:[{target:'meter',instruction:'Open the meter replacement record.'},{target:'previous',instruction:'Calculate usage on the old meter up to its final reading.'},{target:'current',instruction:'Calculate usage on the new meter from its opening reading.'}],
    question:'Which calculation should proceed under the fictional training policy?',hint:'There are two meter registers. Calculate each part separately.',
    options:[
      {id:'two-registers',label:'Use both verified meter intervals: 120 + 80 = 200 kWh',recommended:true,status:'Replacement reconciled',feedback:'The approved changeover record supplies both intervals needed for this example.',customerImpact:'The customer is charged for usage on both meters.',businessImpact:'A traceable handoff avoids a missing or duplicated interval.',nextStep:'Record the replacement reference and calculate the bill from the reconciled usage.'},
      {id:'subtract',label:'Subtract the old meter reading from the new meter reading',recommended:false,status:'Meter mismatch',feedback:'The values are from different registers; subtracting them creates a meaningless negative result.',customerImpact:'The bill could be wrong or delayed.',businessImpact:'Billing staff would need to investigate and correct the account.',nextStep:'Use each meter’s own start and end values.'},
      {id:'new-only',label:'Bill only the 80 kWh recorded after replacement',recommended:false,status:'Earlier usage omitted',feedback:'The old meter’s verified 120 kWh would be left out.',customerImpact:'The customer could receive a later catch-up bill.',businessImpact:'The utility could underbill and need additional correction work.',nextStep:'Include the verified old-meter interval.'}
    ],lesson:'A replacement requires reconciling two meter registers, not a normal single-register subtraction.',knowledgeTopic:'negative',
    source:{label:'Oracle: field activities',url:'https://docs.oracle.com/en/industries/utilities/billing-cloud-service/264/bcs-user-guides/Topics/D1_AG_Understanding_Field_Activities.html'},
    math:{kind:'replacement',oldStart:45600,oldEnd:45720,newStart:100,newEnd:180,usage:200}
  },
  {
    id:'seasonal-spike',title:'The seasonal business',category:'Verified high usage',duration:'7–9 min',
    summary:'A commercial customer’s consumption is high compared with recent months.',
    account:{id:'ACC-1061',meter:'MTR-1061',customerType:'Commercial',period:'Nov 2026'},
    alert:'Current usage is high compared with recent low-season months.',
    evidence:[
      {id:'usage',label:'Current usage',value:'2,480 kWh',meaning:'A field re-read confirms this period’s meter values.'},
      {id:'average',label:'Same month last year',value:'2,390 kWh',meaning:'The comparable seasonal period was also high.'},
      {id:'account',label:'Account context',value:'Seasonal operation documented',meaning:'The customer has confirmed the same seasonal operating pattern in this exercise.'},
      {id:'status',label:'Review state',value:'Evidence collected',meaning:'A human reviewer must record the decision under the simulated policy.'}
    ],
    investigation:[{target:'alert',instruction:'Open the high-use exception.'},{target:'average',instruction:'Compare with the same season last year.'},{target:'account',instruction:'Read the verified field and account notes.'}],
    question:'What does the evidence support now?',hint:'An unusual reading can be genuine; examine the field confirmation and comparable season.',
    options:[
      {id:'accept',label:'Accept the confirmed reading and record the seasonal evidence',recommended:true,status:'Verified for billing',feedback:'The field confirmation and comparable period support using this value in the exercise.',customerImpact:'The customer avoids an unnecessary billing delay.',businessImpact:'The utility can bill verified usage without replacing it with a low-season average.',nextStep:'Document the field result and seasonal comparison before releasing the account.'},
      {id:'average',label:'Replace the confirmed value with a low-season average',recommended:false,status:'Unsupported change',feedback:'A low-season average does not invalidate the verified seasonal reading.',customerImpact:'The customer may face a later catch-up bill.',businessImpact:'The utility may underbill and have to correct the result.',nextStep:'Use the verification and comparable period rather than changing the value without evidence.'},
      {id:'theft',label:'Accuse the customer of theft based on the spike',recommended:false,status:'Unsupported allegation',feedback:'A high reading by itself does not establish theft; this case also includes evidence of legitimate seasonal use.',customerImpact:'The customer could be wrongly accused.',businessImpact:'Staff may waste investigation time and damage trust.',nextStep:'Record the verified facts and use the documented review path.'}
    ],lesson:'A flag can be resolved by evidence that unusual use is genuine.',knowledgeTopic:'high_usage',
    source:{label:'Oracle: review high/low readings',url:'https://docs.oracle.com/en/industries/energy-water/customer-care-billing/24c/ccbcs-user-guides/Topics/C1_BP03MeterRead_Review_High_Low.html'}
  },
  {
    id:'meter-account-mismatch',title:'The wrong meter on the account',category:'Record mismatch',duration:'7–9 min',
    summary:'A reading arrives, but the meter identifier does not match the account’s active service point.',
    account:{id:'ACC-1070',meter:'MTR-1070 expected',customerType:'Commercial',period:'Nov 2026'},
    alert:'Received reading identifies MTR-2070, while the active service point lists MTR-1070.',
    evidence:[
      {id:'account',label:'Active service point',value:'SP-1070 → MTR-1070',meaning:'The account relationship recorded for the period.'},
      {id:'current',label:'Received meter ID',value:'MTR-2070',meaning:'The received reading is associated with a different meter identifier.'},
      {id:'meter',label:'Changeover record',value:'No approved replacement found',meaning:'This does not prove why the IDs differ.'},
      {id:'status',label:'Billing readiness',value:'Needs review',meaning:'The training policy holds the account while the link is investigated.'}
    ],
    investigation:[{target:'alert',instruction:'Open the meter-account mismatch.'},{target:'account',instruction:'Inspect the account’s active service point and meter.'},{target:'current',instruction:'Compare the incoming meter ID to the active record.'}],
    question:'What is the safest next step?',hint:'Confirm which meter actually belongs to the service point before attaching a reading.',
    options:[
      {id:'verify-link',label:'Hold and verify the meter-to-service-point link',recommended:true,status:'Held for identification',feedback:'The conflicting IDs need investigation before a reading is assigned.',customerImpact:'The bill may be delayed while the correct meter is confirmed.',businessImpact:'The utility reduces the chance of charging one account for another meter.',nextStep:'Check installation and collection records; request field verification if required.'},
      {id:'attach-anyway',label:'Attach MTR-2070 to the account and bill immediately',recommended:false,status:'Unverified association',feedback:'The reading’s meter ID conflicts with the active service record.',customerImpact:'The customer could be charged for someone else’s usage.',businessImpact:'The utility may create cross-account billing errors and rework.',nextStep:'Verify the link before making an authorized correction.'},
      {id:'delete',label:'Delete the received reading to clear the warning',recommended:false,status:'Evidence lost',feedback:'Removing evidence does not resolve the mismatch and harms the audit trail.',customerImpact:'A later bill or correction could be delayed.',businessImpact:'The team loses information needed to trace the issue.',nextStep:'Preserve the source record and investigate the relationship.'}
    ],lesson:'A valid-looking number must also belong to the right meter, service point and period.',knowledgeTopic:'meter_to_bill',
    source:{label:'Bynry: meter data management',url:'https://www.bynry.com/learn/what-is-meter-data-management'}
  },
  {
    id:'estimate-reconciliation',title:'An estimated bill meets an actual read',category:'Estimated-to-actual',duration:'8–10 min',
    summary:'Last period was billed using an approved estimate. The verified reading has now arrived.',
    account:{id:'ACC-1084',meter:'MTR-1084',customerType:'Residential',period:'Jan 2027'},
    alert:'The verified actual usage differs from the approved estimate.',
    evidence:[
      {id:'previous',label:'Previous actual register',value:'5,000 kWh',meaning:'The start register for the estimated period.'},
      {id:'current',label:'Later verified register',value:'5,230 kWh',meaning:'The actual register for that same period, confirmed in the fictional case.'},
      {id:'usage',label:'Actual usage',value:'230 kWh',meaning:'5,230 − 5,000 = 230 kWh.'},
      {id:'estimate',label:'Previously billed estimate',value:'200 kWh',meaning:'The approved estimate was 30 kWh below the verified actual usage.'}
    ],
    investigation:[{target:'estimate',instruction:'Open the estimated billing record.'},{target:'current',instruction:'Compare the actual register with the previous actual.'},{target:'usage',instruction:'Calculate the difference between actual and estimated usage.'}],
    question:'What should the operations reviewer do?',hint:'The estimate is already billed; do not bill the entire period twice.',
    options:[
      {id:'reconcile',label:'Reconcile the 30 kWh difference using the approved adjustment workflow',recommended:true,status:'Adjustment for review',feedback:'Actual usage was 230 kWh and 200 kWh was already estimated and billed; the usage difference is 30 kWh.',customerImpact:'The customer receives a clear adjustment subject to the utility’s tariff and rules.',businessImpact:'The utility avoids double billing while correcting the estimate.',nextStep:'Record both values and apply an authorized adjustment; tariffs and fixed charges are not specified here.'},
      {id:'full-again',label:'Bill all 230 kWh again without considering the estimate',recommended:false,status:'Duplicate charge risk',feedback:'The 200 kWh estimate has already been billed.',customerImpact:'The customer risks being charged twice for most of the period.',businessImpact:'The utility may face complaints and refund work.',nextStep:'Reconcile only the applicable difference under the approved workflow.'},
      {id:'ignore',label:'Ignore the actual reading and leave the estimate as final',recommended:false,status:'Unreconciled estimate',feedback:'The verified reading differs from the estimate and the discrepancy needs the configured process.',customerImpact:'The account may remain inaccurate until a later correction.',businessImpact:'Unreconciled estimates can distort billing and revenue reporting.',nextStep:'Review the estimate and actual values together.'}
    ],lesson:'An estimate and a later actual reading must be reconciled without duplicate billing.',knowledgeTopic:'bill_calculation',
    source:{label:'Bynry: validation, estimation and editing',url:'https://www.bynry.com/learn/what-is-vee-in-meter-data-management'},
    math:{kind:'reconciliation',previous:5000,current:5230,actual:230,estimate:200,difference:30}
  },
  {
    id:'zero-active-business',title:'Zero at an operating workshop',category:'Zero usage investigation',duration:'7–9 min',
    summary:'A commercial meter reports no change even though the customer says the workshop operated as normal.',
    account:{id:'ACC-1093',meter:'MTR-1093',customerType:'Commercial',period:'Nov 2026'},
    alert:'A received reading is unchanged from the prior period; the reason is unconfirmed.',
    evidence:[
      {id:'previous',label:'Previous register',value:'22,800 kWh',meaning:'The previous cumulative total.'},
      {id:'current',label:'Current register',value:'22,800 kWh',meaning:'The same received value produces zero calculated usage.'},
      {id:'average',label:'Recent average',value:'1,100 kWh',meaning:'The account typically used more electricity, but the average does not prove this period’s use.'},
      {id:'account',label:'Customer report',value:'Workshop operated normally',meaning:'This report is a reason to investigate; it does not establish a meter fault.'}
    ],
    investigation:[{target:'current',instruction:'Compare current and previous register values.'},{target:'average',instruction:'Review historical usage.'},{target:'account',instruction:'Read the customer’s report.'}],
    question:'What should happen next?',hint:'A zero result can be genuine, but does the evidence here justify checking further?',
    options:[
      {id:'verify',label:'Investigate the reading and arrange verification if needed',recommended:true,status:'Held for verification',feedback:'A normal-operation report plus an unusual zero is a reason to verify; the cause remains unknown.',customerImpact:'A brief delay can prevent an inaccurate bill or surprise adjustment.',businessImpact:'Investigation may prevent underbilling and later rework.',nextStep:'Check the meter data and collection source; request a field read if the available evidence remains insufficient.'},
      {id:'bill-zero',label:'Immediately bill zero without checking',recommended:false,status:'Unverified zero',feedback:'The conflicting account context has not been resolved.',customerImpact:'The customer could face a large correction later if use was omitted.',businessImpact:'The utility could underbill and spend time on re-billing.',nextStep:'Verify the reading before resolving the exception.'},
      {id:'fault',label:'Declare the meter faulty without further evidence',recommended:false,status:'Unconfirmed diagnosis',feedback:'A zero reading and customer report justify investigation but do not establish a device fault.',customerImpact:'The customer may face unnecessary disruption.',businessImpact:'A premature replacement can waste field resources.',nextStep:'Gather meter and communications evidence before identifying a cause.'}
    ],lesson:'A zero reading needs context; investigation is not the same as diagnosis.',knowledgeTopic:'missing_zero',
    source:{label:'Bynry: validation, estimation and editing',url:'https://www.bynry.com/learn/what-is-vee-in-meter-data-management'},math:{kind:'difference',previous:22800,current:22800,usage:0}
  },
  {
    id:'billing-cycle-gate',title:'The billing cycle is ready—almost',category:'Billing readiness',duration:'8–10 min',
    summary:'A manager is preparing a synthetic billing cycle with some readings still under review.',
    account:{id:'Cycle NOV-2026',meter:'Multiple meters',customerType:'Mixed accounts',period:'Nov 2026'},
    alert:'Three accounts are pending review; two more are explicitly held.',
    evidence:[
      {id:'status',label:'Pending exceptions',value:'3 accounts',meaning:'Their reviews have not yet been resolved.'},
      {id:'held',label:'Held accounts',value:'2 accounts',meaning:'The training policy excludes these accounts from the current run.'},
      {id:'eligible',label:'Eligible accounts',value:'495 accounts',meaning:'These fictional accounts have cleared the example’s review checks.'},
      {id:'policy',label:'Training gate',value:'Pending blocks release; held accounts excluded',meaning:'This is a Utilix teaching policy, not a universal utility rule.'}
    ],
    investigation:[{target:'status',instruction:'Inspect the pending exception count.'},{target:'held',instruction:'Review the separately held accounts.'},{target:'policy',instruction:'Read the simulated cycle release policy.'}],
    question:'What can you responsibly do under this training policy?',hint:'The whole-cycle gate and an individual held account are different concepts.',
    options:[
      {id:'resolve-pending',label:'Resolve or explicitly hold the pending reviews before release; exclude held accounts',recommended:true,status:'Release blocked until pending resolved',feedback:'The stated teaching gate does not allow release while cases remain pending. Held accounts are excluded rather than silently billed.',customerImpact:'Some customers may wait for follow-up; eligible accounts can proceed once the gate is satisfied.',businessImpact:'The utility avoids releasing unchecked cases while keeping hold decisions visible.',nextStep:'Review the three pending cases, record actions, then re-check the gate.'},
      {id:'release-all',label:'Release every account now, including pending and held items',recommended:false,status:'Training policy violated',feedback:'This contradicts the stated gate and ignores unresolved evidence.',customerImpact:'Some customers could receive bills based on unchecked data.',businessImpact:'The utility may face re-billing, complaints and audit issues.',nextStep:'Return to the queue and record authorized decisions first.'},
      {id:'delete-alerts',label:'Delete the pending alerts to make the counter zero',recommended:false,status:'Audit trail damaged',feedback:'Removing alerts does not validate the underlying readings or resolve the work.',customerImpact:'An unreviewed reading might reach the customer.',businessImpact:'The utility loses traceability and cannot demonstrate why a case was cleared.',nextStep:'Preserve evidence and resolve or hold cases using the documented training process.'}
    ],lesson:'Explain account eligibility separately from a whole-cycle release gate.',knowledgeTopic:'bill_calculation',
    source:{label:'Oracle: review high/low readings',url:'https://docs.oracle.com/en/industries/energy-water/customer-care-billing/24c/ccbcs-user-guides/Topics/C1_BP03MeterRead_Review_High_Low.html'}
  }
]
