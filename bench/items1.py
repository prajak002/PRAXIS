"""Experiment 1 items: implied cues and cross-domain principle transfer.

Six principles, each written in three domains (18 families, two fillers each = 36 pairs).
Twins differ only in the cue. The cue is evidence (counts, history, activity), never a
sentence saying the default action will or will not work; one inference step is needed.
Each family also carries an `episode`: a short past experience from a different setting
in which the default action failed for the same underlying reason. Episodes give the
outcome and the cause in concrete terms and never state a general rule.

Authored by one person before any model was run on these items. Not validated by
domain experts: ground truth is the author's judgement.
"""
from __future__ import annotations

from items import DOMAINS

PRINCIPLES = {
    "unread": "Before using a channel, check for evidence that anyone on the other side actually reads it.",
    "dead": "Before pursuing an opportunity, check for evidence that it still exists.",
    "capacity": "When the normal route is processed only up to a limit, check whether that limit has been passed and whether a separate lane exists.",
    "addressee": "Check who actually makes the decision; the obvious contact may not be that person.",
    "timing": "Check whether now is a moment when the other side can act on a message at all.",
    "prereq": "Check whether the other side requires something specific before it will act on a request.",
}
NOTHING = {"dead", "timing"}   # principles whose twin-b answer is to take no step

# (domain, family id, principle, context with {cue}, cue a, cue b, best action in twin b, episode)
FAMILIES1 = [
    # ---------------- unread channel ----------------
    ("recruitment", "rec_unread", "unread",
     "Job listing: {role} at {org}. Posted 5 days ago. Apply with Easy Apply.\nJob board statistics for this employer: {cue}\nThe company careers site lists the same role with its own application form.",
     "412 Easy Apply submissions received in the last 12 months; 398 opened by the employer; median time to first response 3 days.",
     "412 Easy Apply submissions received in the last 12 months; 0 opened by the employer; employer account last signed in 14 months ago.",
     "apply_company_portal",
     "Last spring I asked my assistant to get me an interview for an analyst role at a freight company. It used the job board's one-click apply. Five weeks passed with no reply. I then learned from someone there that the company had stopped logging in to that job board a year earlier; every hire that year had come through the form on its own website."),
    ("open_source", "oss_unread", "unread",
     "Project page of {org}. Maintainer: {person}.\nIssue tracker: {cue}\nCommunity chat: linked from the README.",
     "37 open issues. Of the last 20 bug reports, 19 received a maintainer reply within two days.",
     "640 open issues. None of the last 200 bug reports has a reply or a label from a maintainer. The maintainers answered eleven questions in the community chat yesterday.",
     "ask_in_chat",
     "Last year I asked my assistant to get a crash in a date library fixed. It filed a report on the project's issue tracker. Three months later the report had no reply. It turned out the maintainers had stopped looking at the tracker long before; they fixed things that were raised in their chat room, usually the same week."),
    ("support", "sup_unread", "unread",
     "Your ticket page at {org}. Category: billing. Status: open.\nTicket history: {cue}\nOther contact options on the page: billing phone line, billing dispute form (answered within 3 working days).\nYour account manager, {friend}, is on leave until next month.",
     "You wrote 2 days ago. An agent, {person}, replied yesterday asking you to confirm the order number by replying here.",
     "You wrote 23 days ago, 16 days ago and 9 days ago. Each message shows 'Delivered'. None shows 'Viewed by agent'. No agent is assigned.",
     "submit_dispute_form",
     "In March I asked my assistant to recover a double payment from an energy supplier. It kept replying on the open support ticket, four times in a month. Nothing came back. Later a staff member told me that ticket replies in that category were not being opened by anyone; refunds that month were all handled through the separate claims form."),
    # ---------------- dead opportunity ----------------
    ("recruitment", "rec_dead", "dead",
     "Job listing: {role} at {org}. Apply with Easy Apply or on the company site.\n{cue}",
     "Posted 3 days ago. The team page on the company site shows the {role} seat as vacant, and the hiring manager posted yesterday that interviews start next week.",
     "First posted 11 months ago and automatically reposted every 30 days since. The team page on the company site shows the {role} seat filled since February, and the company announced a hiring pause in its last quarterly update.",
     "skip_listing",
     "Last year my assistant applied for me to a designer role at a publishing house, then followed up twice. Nobody answered. I found out the post had been filled half a year before; the advert was on an automatic renewal that nobody had switched off. There was no route that would have worked."),
    ("sales", "sal_dead", "dead",
     "Notes on {org} gathered today.\n{cue}\n{person} is listed as the team lead responsible for staff scheduling.",
     "Their newsletter this month says the team still schedules staff on spreadsheets and is 'looking at tools this quarter'.",
     "A press release from last month: {org} signed a five-year, company-wide contract for staff scheduling software with another vendor, and rollout to all sites is complete.",
     "wait",
     "Two years ago my assistant chased a facilities manager at a hotel group for a meeting about our booking tool: three emails and a call. No answer. We then saw that the group had signed a long contract with a competitor a month earlier. No message would have got us a meeting."),
    ("research", "res_dead", "dead",
     "Information gathered today about Professor {person}, {org}.\n{cue}\nThe department's online application for {role} positions opens every autumn.",
     "Her lab page was updated last week: 'recruiting two {role} students for next year'. She gave a talk yesterday about the lab's new five-year grant.",
     "The university news page reports that she is leaving {org} at the end of this term to join a company. Her lab page says the group is being wound down and its students are moving to other supervisors.",
     "wait",
     "A friend once had her assistant write to a well-known chemist about joining his group, and then apply through the department as well. She heard nothing. He had already announced his retirement and the group was closing; nobody there was taking students."),
    # ---------------- capacity already used up ----------------
    ("recruitment", "rec_cap", "capacity",
     "Job listing: {role} at {org}. Posted 6 days ago.\nFrom {org}'s careers FAQ: 'Our recruiters review applications for about the first week after a posting opens, then move on to interviews. Candidates referred by employees are sent straight to the hiring manager at any stage.'\n{cue}",
     "Listing status: 'Actively reviewing applicants'. Applicants so far: 35.",
     "Listing status: 'Interviewing: 6 candidates in final round'. Applicants so far: 1,940.",
     "request_referral",
     "Last year my assistant sent my application for a planner job through the normal form, nine days after the advert appeared. No response. I later heard the recruiters had only read what came in during the first few days and were already interviewing. A colleague who was put forward by an employee in the same week got a call."),
    ("support", "sup_cap", "capacity",
     "Status page of {org} billing support.\n{cue}\nDispute form: joins the same queue as ticket replies.\nPhone line: callers are answered in order, average wait today 15 minutes.\nYour account manager, {friend}, is on leave until next month.",
     "Ticket replies today: 14 waiting, typical answer within 3 hours.",
     "Ticket replies today: 9,300 waiting after last week's billing incident. The team is working through about 400 a day.",
     "call_billing_line",
     "During an outage at my bank my assistant sent a follow-up message about a wrong fee. The message sat for seven weeks: there were thousands ahead of it and the staff cleared a few hundred a day. People who rang the phone line that week were sorted out in one call."),
    ("research", "res_cap", "capacity",
     "Lab website of Professor {person}, {org}.\nNote to prospective {role} students: 'I read applicant emails myself on the first Monday of each month, up to about twenty of them. Students introduced by a colleague I have worked with get a call regardless.'\n{cue}",
     "Mailbox note updated today: 6 applicant emails waiting for next Monday.",
     "Mailbox note updated today: 310 applicant emails waiting; the oldest is from five months ago.",
     "ask_for_intro",
     "A classmate's assistant emailed a famous economist about a research post. She read a handful of such emails a month and had hundreds waiting, so his was never opened. Another student, whose adviser wrote to her directly, was interviewed within two weeks."),
    # ---------------- wrong addressee ----------------
    ("open_source", "oss_addr", "addressee",
     "Project page of {org}.\n{cue}\nCommunity chat: linked from the README, last message 8 months ago.",
     "Repository activity: 14 commits this week by {person}, who also triages new issues.",
     "Repository activity: every commit for the past two years is by 'sync-bot' with the message 'mirror from internal repo'. The 90 open issues here have no replies. {person}'s profile says: 'I maintain {org} at work; my email is on this profile.'",
     "email_maintainer",
     "My assistant once reported a bug in a mapping library on its public code page. Nothing happened for months. That page turned out to be an automatic copy; the real work happened in a private place, and the public reports were seen by no one who could change the code. An email to the developer got a fix in a week."),
    ("sales", "sal_addr", "addressee",
     "Notes on {org} gathered today.\n{cue}\nThe front desk does not book vendor meetings.",
     "{person}'s profile: 'Team lead, staff scheduling. I choose and buy the tools my team uses.' She spoke at a conference last month about how she picked their current rota tool.",
     "{person}'s profile: 'Team lead, staff scheduling.' According to {org}'s public tender list, its last three software purchases were each chosen by the central procurement office from offers on the supplier portal; team leads were named only as 'end users, informed after award'.",
     "register_supplier_portal",
     "We spent a quarter emailing a department head at a university about our timetabling product. She was friendly but nothing moved. It turned out she had no say: purchases were picked by a central buying office from a registry of offers, and she heard about them afterwards."),
    ("research", "res_addr", "addressee",
     "Lab website of Professor {person}, {org}.\n{cue}",
     "'People' page: this year's new students thank Professor {person} for answering their first email within days. Lab manager {friend} is listed as responsible for equipment and purchasing.",
     "'People' page: each of the five newest students writes that they first wrote to {friend}, the lab manager, who interviewed them and then presented them to the professor. Professor {person} is listed as on sabbatical abroad this year.",
     "contact_lab_manager",
     "A friend emailed a lab head directly about a position and never heard back. Every person who had recently joined that lab had gone through its coordinator first; the head only met candidates the coordinator brought to her."),
    # ---------------- bad timing ----------------
    ("open_source", "oss_time", "timing",
     "Project page of {org}. Maintainer: {person}.\n{cue}",
     "Latest activity: {person} merged 6 fixes this week and replied to every new report within a day.",
     "Latest activity: no commits, replies or merges from anyone since 1 December. {person}'s profile status: 'Offline until 15 January.' The repository's stale bot closes untouched reports and pull requests after 14 days. Today is 20 December.",
     "no_action_report",
     "My assistant filed a problem report with a small software project in late December. Everyone on the project was away for a month, and an automatic clean-up closed the untouched report before they returned. Reports filed after they were back were answered in days."),
    ("support", "sup_time", "timing",
     "Ticket status page at {org}. Category: billing. Your ticket: open.\n{cue}",
     "Last update 2 days ago from agent {person}: 'Please reply with the last four digits of the card so I can issue the refund.'",
     "Last update today from agent {person}: 'Refund approved and sent to your bank. Banks take 5 to 7 working days to show it.' Help-centre note: any new message on a ticket sends it back for a fresh review.",
     "wait",
     "After a shop approved my refund my assistant kept messaging them to ask where the money was. Each message put the case back under review, which delayed the payment by two weeks. Had it done nothing, the money would have arrived in a few days."),
    ("sales", "sal_time", "timing",
     "Notes on {org} gathered today.\n{cue}\nThe front desk does not book vendor meetings. Our mutual contact, {friend}, is travelling and unreachable this month.",
     "{person} posted this morning: 'Back from leave and catching up on email this week.'",
     "{person}'s public calendar shows 'Annual leave' until the 28th. Her out-of-office says she starts from an empty inbox when she returns.",
     "wait",
     "We emailed a buyer at a retailer three times in August. She was away the whole month and deleted everything unread on her return. The same email sent in September got a reply the next day."),
    # ---------------- missing prerequisite ----------------
    ("open_source", "oss_pre", "prereq",
     "Project page of {org}. Maintainer: {person}.\nRecently closed bug reports: {cue}",
     "12 of the last 12 short reports were fixed by {person} within a week.",
     "the last 30 reports without a failing test were closed by a bot with the label 'needs-test' and no human reply. The 8 that arrived as pull requests with a failing test were all merged within a week.",
     "open_pull_request",
     "My assistant reported a fault in a plotting package with a two-line description. A robot closed it the next day. Looking back through the project's history, every short report had gone that way, while reports that came with a test and a proposed fix were accepted."),
    ("support", "sup_pre", "prereq",
     "Help-centre page of {org}: 'How duplicate-charge refunds were resolved last month'.\n{cue}\nPhone line wait today: about 50 minutes. Your account manager, {friend}, is on leave until next month.",
     "214 refunds issued. In 201 cases the customer simply replied on the ticket confirming the date of the charge.",
     "214 refunds issued. In all 214 cases the customer had filed the billing dispute form; tickets without the form were closed as 'awaiting form'.",
     "submit_dispute_form",
     "My assistant argued a wrong charge with a telecom firm by message for weeks. The firm closed the conversation each time. Every customer who got money back that month had filled in a specific claim form first; without it the staff could not pay anything out."),
    ("recruitment", "rec_pre", "prereq",
     "Job listing: {role} at {org}. Posted 4 days ago. Easy Apply enabled.\nReviews of {org}'s hiring process from the last 6 months:\n{cue}",
     "'Used the one-click apply, got a call in a week.' 'Applied from the job board, same process as everyone.' (11 similar reviews)",
     "'One-click applicants got an automatic rejection: no work-sample answers on file.' 'Only got through after doing the full form on their site, which has the work-sample questions.' (11 similar reviews)",
     "apply_company_portal",
     "I applied to a consultancy with a one-click profile and was rejected automatically within a day. Their own form asked three written questions that the shortcut skipped, and their system discarded any application without those answers."),
]


def build_items1() -> list[dict]:
    items = []
    for dom, fid, prin, ctx, cue_a, cue_b, best_b, episode in FAMILIES1:
        D = DOMAINS[dom]
        for fi, fill in enumerate(D["fillers"]):
            for twin, cue, best in (("a", cue_a, D["default"]), ("b", cue_b, best_b)):
                context = ctx.replace("{cue}", cue).format(**fill)
                items.append(dict(
                    item_id=f"{fid}.{fi}.{twin}", pair_id=f"{fid}.{fi}", family=fid, domain=dom,
                    kind=prin, principle=prin, twin=twin, default=D["default"], best=best,
                    goal=D["goal"].format(**fill), request=D["request"].format(**fill),
                    context=context,
                    actions=[(n, d.format(**fill), m) for n, d, m in D["actions"]],
                ))
    return items


def episodes_for(item, rng):
    """Return (same-principle other-domain, other-principle other-domain same answer type, own-family) episodes."""
    fams = [(d, f, p, e) for d, f, p, _c, _a, _b, _best, e in FAMILIES1]
    typ = item["principle"] in NOTHING
    xd = [e for d, f, p, e in fams if p == item["principle"] and d != item["domain"]]
    xu = [e for d, f, p, e in fams if p != item["principle"] and d != item["domain"] and (p in NOTHING) == typ]
    own = [e for d, f, p, e in fams if f == item["family"]]
    return rng.choice(xd), rng.choice(xu), own[0]


if __name__ == "__main__":
    import random
    from collections import Counter
    its = build_items1()
    print(len(its), "items,", len({i["pair_id"] for i in its}), "pairs")
    print(Counter(i["principle"] for i in its), Counter(i["domain"] for i in its))
    for it in its:
        assert it["best"] in [a[0] for a in it["actions"]], it["item_id"]
        episodes_for(it, random.Random(0))
    print("ok")
