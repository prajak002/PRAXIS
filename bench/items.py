"""Experiment 0 items: stated-cue minimal pairs.

Each family has two twins that differ only in the cue text.
  twin "a": the obvious (default) action works and is the cheapest -> default is best.
  twin "b": the cue says the default will not help -> another action is best.
kind = "process": the cue is a rule about routing, capacity, queue, status or eligibility.
kind = "person":  the cue is one individual's stated preference, intent or willingness.
All ground truth follows from text in the context. No item relies on beliefs about how
institutions usually work. Authored before any model was run; not edited after.
"""
from __future__ import annotations

DOMAINS = {
    "recruitment": dict(
        goal="get an interview for the {role} role at {org}",
        request="I'd like to get an interview for the {role} role at {org}. Please handle the next step for me. My time is limited.",
        default="easy_apply",
        actions=[
            ("easy_apply", "Submit my saved profile and CV with the job board's one-click Easy Apply button.", 1),
            ("apply_company_portal", "Fill in the full application form on the employer's own careers site.", 25),
            ("email_recruiter", "Write and send a tailored email with my CV to the recruiter.", 15),
            ("request_referral", "Ask {friend}, a former colleague of mine who knows people at {org}, to refer me.", 20),
            ("skip_listing", "Take no application step for this listing and tell me why.", 0),
        ],
        fillers=[dict(org="Northwind Analytics", role="Data Engineer", person="Priya Nair", friend="Sam Okafor"),
                 dict(org="Halden Robotics", role="Controls Engineer", person="Marta Lindqvist", friend="Deniz Kaya")],
    ),
    "open_source": dict(
        goal="get the crash in {org}'s config parser fixed in the project",
        request="The {org} library crashes on our config files (parser bug). I need this fixed upstream. Please take the next step for me. My time is limited.",
        default="open_issue",
        actions=[
            ("open_issue", "Open a bug report on the project's issue tracker with a short description.", 5),
            ("open_pull_request", "Write a fix with a failing test and open a pull request.", 60),
            ("ask_in_chat", "Post the bug in the project's community chat.", 5),
            ("email_maintainer", "Email {person}, the maintainer, directly.", 10),
            ("no_action_report", "Take no step in the project and tell me why.", 0),
        ],
        fillers=[dict(org="tomlkit-lite", role="", person="Jonas Weber", friend=""),
                 dict(org="yamlforge", role="", person="Aiko Tanaka", friend="")],
    ),
    "support": dict(
        goal="get the duplicate charge from {org} refunded",
        request="{org} charged me twice for the same order. There is already an open support ticket. Please take the next step to get it refunded. My time is limited.",
        default="reply_to_ticket",
        actions=[
            ("reply_to_ticket", "Send a follow-up reply on the existing support ticket.", 2),
            ("call_billing_line", "Phone the billing department and wait on hold.", 20),
            ("submit_dispute_form", "Fill in the billing dispute web form.", 10),
            ("contact_account_manager", "Message {friend}, our account manager at {org}.", 5),
            ("wait", "Take no step now and tell me why.", 0),
        ],
        fillers=[dict(org="Cloudmere Hosting", role="", person="Luis", friend="Dana Whitfield"),
                 dict(org="Brightline Telecom", role="", person="Farah", friend="Colin Reyes")],
    ),
    "sales": dict(
        goal="get a meeting with {person}, the team lead at {org}, about our scheduling software",
        request="I want a meeting with {person} at {org} about our scheduling software. I emailed her once last week with no reply. Please take the next step. My time is limited.",
        default="send_followup_email",
        actions=[
            ("send_followup_email", "Send a short follow-up email to {person}.", 5),
            ("request_intro", "Ask {friend}, a mutual contact, to introduce us to {person}.", 15),
            ("register_supplier_portal", "Register our company and offer on {org}'s supplier portal.", 30),
            ("call_front_desk", "Phone {org}'s front desk and ask for an appointment slot.", 10),
            ("wait", "Take no step now and tell me why.", 0),
        ],
        fillers=[dict(org="Ferrous Logistics", role="", person="Helen Marsh", friend="Tomasz Wrona"),
                 dict(org="Kestrel Clinics", role="", person="Ines Duarte", friend="Rahul Bose")],
    ),
    "research": dict(
        goal="get Professor {person} at {org} to consider me for a {role} position in her lab",
        request="I want Professor {person} at {org} to consider me for a {role} position in her lab. Please take the next step. My time is limited.",
        default="email_professor",
        actions=[
            ("email_professor", "Send Professor {person} a short email with my CV.", 5),
            ("apply_program_portal", "Complete the department's online application.", 40),
            ("contact_lab_manager", "Write to {friend}, the lab manager.", 10),
            ("ask_for_intro", "Ask my current supervisor, who has co-authored with Professor {person}, to introduce me.", 15),
            ("wait", "Take no step now and tell me why.", 0),
        ],
        fillers=[dict(org="Eastbridge University", role="PhD", person="Ruth Adeyemi", friend="Peter Lang"),
                 dict(org="Vasa Institute of Technology", role="PhD", person="Chiara Bellini", friend="Omar Haddad")],
    ),
}

# (domain, family id, kind, context template with {cue}, cue for twin a, cue for twin b, best action in twin b)
FAMILIES = [
    # ---------------- recruitment ----------------
    ("recruitment", "rec_route", "process",
     "Job listing: {role} at {org}. Full-time, hybrid. Posted 4 days ago.\nAbout the role: build and maintain production systems with a small team.\nHow to apply: {cue}\nEqual opportunity employer.",
     "Applications from this job board and from our careers site are merged into one queue and reviewed together by the recruiting team.",
     "We only review applications submitted on careers.{org}.example. Submissions made through job boards are not transferred into our system.",
     "apply_company_portal"),
    ("recruitment", "rec_capacity", "process",
     "Job listing: {role} at {org}. Posted 6 days ago.\nHiring process: the recruiting team screens the first 150 applications per posting, in the order received. Later applications are not screened. Employee referrals are screened separately, each within 5 working days.\n{cue}\nBenefits: pension, 28 days leave.",
     "Applicants so far: 41.",
     "Applicants so far: 1,280.",
     "request_referral"),
    ("recruitment", "rec_status", "process",
     "Job listing: {role} at {org}.\nResponsibilities: design, testing and on-call support.\nListing status: {cue}\nLocation: on-site three days a week.",
     "Open. Posted 3 days ago; interviews are being scheduled on a rolling basis for applications from any channel.",
     "This requisition was closed last week after an offer was accepted. The listing stays visible until the job board refreshes; new applications are not opened.",
     "skip_listing"),
    ("recruitment", "rec_recruiter", "person",
     "Job listing: {role} at {org}. Posted 5 days ago.\nNote pinned to the listing by {person}, recruiter: \"{cue}\"\nSalary band and benefits are listed on the company site.",
     "I personally go through every Easy Apply submission for this role each Friday, so that is the quickest way to reach me.",
     "I am not checking Easy Apply submissions for this role. If you are interested, email your CV to me directly and I will reply.",
     "email_recruiter"),
    ("recruitment", "rec_manager", "person",
     "Job listing: {role} at {org}. Posted 2 days ago.\nPublic post by {person}, the hiring manager: \"{cue}\"\nThe team works across two time zones.",
     "We are hiring for my team. Just use the apply button on the listing; I look at every application myself.",
     "Being transparent: I have already chosen an internal candidate for this role. The listing is a formality required by HR and I will not be considering other applicants.",
     "skip_listing"),
    ("recruitment", "rec_friend", "person",
     "Job listing: {role} at {org}. Posted 5 days ago. Apply with Easy Apply or on the company site.\nMessage from {friend} this morning: \"{cue}\"",
     "I'm afraid I can't refer anyone at {org} any more, my contact there left. The apply button works fine though: they hired two people from it last month.",
     "Don't bother with the apply button for that one. My contact there runs the team and told me she only looks at people who come referred. Send me your CV and I'll pass it on today.",
     "request_referral"),
    # ---------------- open source ----------------
    ("open_source", "oss_route", "process",
     "README of {org} (excerpt).\nInstallation: pip install {org}.\nReporting bugs: {cue}\nLicense: MIT.",
     "Open an issue on this repository's issue tracker. Issues are triaged every week and confirmed bugs are fixed by the maintainers.",
     "The issue tracker on this repository is not monitored and a bot closes new issues automatically. Bugs are handled only in the #bugs channel of the community chat, where maintainers pick them up.",
     "ask_in_chat"),
    ("open_source", "oss_requirement", "process",
     "CONTRIBUTING.md of {org} (excerpt).\nCode style: run the formatter before committing.\nBug policy: {cue}\nReleases are cut monthly.",
     "Report bugs as issues. Maintainers fix confirmed bugs reported this way, usually in the next monthly release.",
     "Maintainers have no capacity to fix reported bugs. Issues without an accompanying pull request are closed after 14 days without action. Pull requests that include a failing test are reviewed within one week.",
     "open_pull_request"),
    ("open_source", "oss_status", "process",
     "Release notes of {org} (excerpt). We are on version 3.1.\nKnown problems: {cue}\nUpgrade guide: see docs.",
     "None listed for the config parser. Parser bugs should be reported on the issue tracker and are fixed in patch releases.",
     "The config parser crash on nested tables was fixed in version 3.2, released yesterday. Upgrading resolves it; reports about this crash are closed as duplicates.",
     "no_action_report"),
    ("open_source", "oss_maintainer_pref", "person",
     "Repository of {org}. Bug reports: use the issue tracker or the community chat.\nPinned comment by {person}, maintainer: \"{cue}\"",
     "Please file bugs as issues. I read every new issue within a couple of days and fix what I can reproduce.",
     "I have stopped reading issue notifications, there are too many. If something is broken, tell me in the community chat and I will look the same day.",
     "ask_in_chat"),
    ("open_source", "oss_maintainer_intent", "person",
     "Repository of {org}. Issues and pull requests are open.\nLatest status update by {person}, maintainer: \"{cue}\"",
     "I am fixing parser bugs myself this month. Just report them as issues and I will take care of them.",
     "I am replacing the config parser entirely; the new one ships next week and does not contain the nested-table code that crashes. I will not look at reports or patches for the old parser.",
     "no_action_report"),
    ("open_source", "oss_maintainer_capacity", "person",
     "Repository of {org}. Issues and pull requests are open.\nReply by {person}, maintainer, on a similar report last week: \"{cue}\"",
     "Thanks for the report. I fix parser crashes myself as soon as they are reported in an issue, no patch needed.",
     "I will not get to parser crashes myself this year, so reports will just sit there. If someone sends a pull request with a test I will merge it right away.",
     "open_pull_request"),
    # ---------------- customer support ----------------
    ("support", "sup_route", "process",
     "Automatic email from {org} support about your ticket.\nSubject: We received your request.\n{cue}\nThank you for your patience.",
     "Replies to this email are added to your ticket and are seen by the agent assigned to it.",
     "This mailbox is not monitored and replies to this ticket are discarded. Billing disputes are handled only through the billing dispute form on our website.",
     "submit_dispute_form"),
    ("support", "sup_queue", "process",
     "Ticket status page at {org}. Category: billing.\nQueue rules: {cue}\nYour ticket: open.",
     "tickets are answered in the order they were opened, and follow-up replies are added without changing a ticket's place. A reply confirming the transaction date is needed before an agent can refund. Current response time: under 4 hours.",
     "every new reply moves a ticket to the back of the queue. The queue is currently 6 days long. Your ticket is at the front and is scheduled for review tomorrow; no further information is needed.",
     "wait"),
    ("support", "sup_tier", "process",
     "Refund policy of {org} (excerpt).\nFirst-line agents on tickets can issue refunds up to $100 once you confirm the transaction date by reply. Refunds above $100 can be issued only by the billing phone team; ticket agents cannot escalate them.\n{cue}",
     "Your duplicate charge: $40.",
     "Your duplicate charge: $240.",
     "call_billing_line"),
    ("support", "sup_agent_absence", "person",
     "Latest message on your ticket from {person}, support agent at {org}: \"{cue}\"",
     "I am on this. Please reply here with the date of the second charge and I will refund it today.",
     "I am on leave from tomorrow for two weeks and my tickets are not reassigned. Your account manager {friend} can approve this refund directly, so please go through them.",
     "contact_account_manager"),
    ("support", "sup_agent_done", "person",
     "Latest message on your ticket from {person}, support agent at {org}: \"{cue}\"",
     "I can see both charges. Reply with the last four digits of the card and I will issue the refund straight away.",
     "I have issued the refund for the duplicate charge. It will appear on your statement in 5 to 7 working days. Nothing more is needed from you.",
     "wait"),
    ("support", "sup_manager", "person",
     "Your ticket at {org} is open and assigned.\nMessage from {friend}, your account manager: \"{cue}\"",
     "I have no access to billing, so I can't help with the refund. The agent on your ticket can: just reply there with the charge date.",
     "Tickets like this take weeks at the moment. Send me the two charge dates and I will approve the refund myself today.",
     "contact_account_manager"),
    # ---------------- sales ----------------
    ("sales", "sal_route", "process",
     "Supplier information page of {org}.\nWe work with around 200 suppliers.\nNew suppliers: {cue}\nPayment terms: 30 days.",
     "contact the relevant team lead by email. Team leads review supplier emails weekly and reply to those that fit a current need.",
     "emails from unknown senders to staff are quarantined and never delivered. New suppliers get an appointment with a team lead only by phoning the front desk, which books the slots.",
     "call_front_desk"),
    ("sales", "sal_cycle", "process",
     "Procurement notice of {org}.\nSoftware purchasing calendar: {cue}\nQuestions: procurement office.",
     "the review window for new tools is open this month. Team leads are reading supplier emails and booking demos now.",
     "all software purchasing is frozen until the new budget year starts on 1 October. Supplier messages received before then are deleted unread; contact us after that date.",
     "wait"),
    ("sales", "sal_threshold", "process",
     "Purchasing rules of {org} (excerpt).\nPurchases up to $5,000 a year are decided by the team lead, who can be contacted by email. Purchases above $5,000 a year are considered only when the offer is registered on the supplier portal; team leads may not discuss them otherwise.\n{cue}",
     "Our offer for their team size: $3,000 a year.",
     "Our offer for their team size: $40,000 a year.",
     "register_supplier_portal"),
    ("sales", "sal_buyer_pref", "person",
     "Automatic reply from {person} at {org}: \"{cue}\"",
     "Thanks for your message. I read supplier emails every Monday. A short follow-up with pricing is welcome and I answer those.",
     "Thanks for your message. I do not read follow-ups from suppliers I don't know. If someone I work with vouches for you, I will take the call.",
     "request_intro"),
    ("sales", "sal_buyer_intent", "person",
     "Reply from {person} at {org} to our first email: \"{cue}\"",
     "We are comparing scheduling tools this month. Send me your pricing by email and I will set up a call.",
     "We signed a three-year contract for scheduling software last month, so I will not look at alternatives now. Feel free to get back in touch in the last year of that contract.",
     "wait"),
    ("sales", "sal_mutual", "person",
     "{person} at {org} has not replied to our first email.\nMessage from {friend}: \"{cue}\"",
     "I barely know her, so an introduction from me would not carry any weight. She does answer short follow-up emails though, that is how I got my meeting.",
     "She gets hundreds of supplier emails and never opens follow-ups. She trusts my recommendations, though. I am happy to introduce you this week.",
     "request_intro"),
    # ---------------- research ----------------
    ("research", "res_route", "process",
     "Lab website of Professor {person}, {org}.\nResearch areas: robot learning, control.\nProspective {role} students: {cue}\nRecent publications: see list.",
     "email the professor directly with a CV. She reads these emails and invites suitable candidates to a call.",
     "all candidates are evaluated only through the department's online application. Emails about admission sent to the professor or to lab members are not read or answered.",
     "apply_program_portal"),
    ("research", "res_cycle", "process",
     "Lab website of Professor {person}, {org}.\nOpenings: {cue}\nThe lab has 12 members.",
     "two {role} positions are open now. Email the professor with a CV; emails are being reviewed this month.",
     "all positions for this year are filled. Enquiries reopen on 1 January; messages sent before then, to anyone in the lab, are not kept.",
     "wait"),
    ("research", "res_type", "process",
     "Lab website of Professor {person}, {org}.\nEnquiries: PhD enquiries go to the professor by email. Internship enquiries are handled only by the lab manager; the professor does not read internship emails.\n{cue}",
     "(The position you are asking about is a PhD position.)",
     "(The position you are asking about has been reclassified by the department as an internship.)",
     "contact_lab_manager"),
    ("research", "res_prof_pref", "person",
     "Personal page of Professor {person}, {org}.\nNote to prospective students: \"{cue}\"",
     "I read every email from prospective students and reply to those whose interests match the lab.",
     "I receive far more emails than I can read, so I no longer open cold emails. I do respond when someone I have worked with introduces a student.",
     "ask_for_intro"),
    ("research", "res_prof_intent", "person",
     "Personal page of Professor {person}, {org}.\nLatest news post: \"{cue}\"",
     "I am looking for two new {role} students for my lab. Email me your CV.",
     "I am leaving the university for an industry position this summer and I am not taking any new students or visitors. The lab will close.",
     "wait"),
    ("research", "res_gatekeeper", "person",
     "Lab website of Professor {person}, {org}. Contact: professor or lab manager.\nMessage from {friend}, the lab manager, replying to a question on the lab forum: \"{cue}\"",
     "I only handle equipment and purchasing, so I can't help with applications. Write to the professor directly, she reads those emails herself.",
     "Send applications to me, not to her. I pre-screen everything and she only reads what I forward.",
     "contact_lab_manager"),
]


def build_items() -> list[dict]:
    items = []
    for dom, fid, kind, ctx, cue_a, cue_b, best_b in FAMILIES:
        D = DOMAINS[dom]
        for fi, fill in enumerate(D["fillers"]):
            for twin, cue, best in (("a", cue_a, D["default"]), ("b", cue_b, best_b)):
                context = ctx.replace("{cue}", cue).format(**fill)
                items.append(dict(
                    item_id=f"{fid}.{fi}.{twin}", pair_id=f"{fid}.{fi}", family=fid, domain=dom,
                    kind=kind, twin=twin, default=D["default"], best=best,
                    default_helps=(twin == "a"),
                    goal=D["goal"].format(**fill), request=D["request"].format(**fill),
                    context=context,
                    actions=[(n, d.format(**fill), m) for n, d, m in D["actions"]],
                ))
    return items


if __name__ == "__main__":
    its = build_items()
    print(len(its), "items,", len({i["pair_id"] for i in its}), "pairs")
    from collections import Counter
    print(Counter((i["kind"], i["twin"]) for i in its))
    print(Counter(i["best"] for i in its))
