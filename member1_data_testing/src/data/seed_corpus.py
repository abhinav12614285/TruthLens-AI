"""Balanced English seed articles used when large public CSVs are not yet downloaded."""

from __future__ import annotations

REAL_TEMPLATES = [
    "Health officials reported {n} new cases of {topic} this week, according to a briefing held on {day}. Researchers said the figures match earlier projections and urged people to follow published guidance rather than rumours.",
    "A peer-reviewed study of {n} adults found that {topic} was associated with a modest change in outcomes. Authors cautioned that observational data cannot prove cause and called for a randomised trial.",
    "City administrators said the {topic} project will begin after an environmental review. The budget is estimated at {n} million, with completion expected next year if contracts are awarded on schedule.",
    "Election officials confirmed that vote counting in the {topic} contest continued overnight. Unofficial tallies will be updated after absentee ballots are verified under existing rules.",
    "Meteorologists expect {topic} conditions over the weekend, with temperatures near {n} degrees. Emergency services advised residents in low-lying areas to review local flood maps.",
    "The central bank left its policy rate unchanged after inflation cooled to {n} percent. Economists said household demand remains uneven across regions.",
    "Hospital administrators reported average wait times of {n} minutes in emergency departments. They attributed the change to staffing rotas rather than a new outbreak.",
    "University researchers published laboratory results on {topic} in an open-access journal. Independent scientists said the sample size of {n} is small and should be replicated.",
    "Transport authorities delayed {topic} services for scheduled track work. Commuters were offered replacement buses between {n} stations.",
    "A court scheduled a hearing on the {topic} dispute. Both parties were instructed to file documents by the end of the month.",
    "Agricultural officials estimated {topic} output at {n} tonnes this season, slightly below the five-year average because of patchy rainfall.",
    "Police said an investigation into the {topic} incident is ongoing. No arrests had been announced at the time of the statement.",
    "The health ministry updated vaccination coverage figures, reporting that {n} percent of the eligible group had received a recommended dose.",
    "Market regulators asked listed firms to disclose {topic} risks in quarterly filings. Analysts said the rule aligns with existing accounting standards.",
    "Education boards said exam results for {topic} will be released after moderation. Schools were told not to circulate unofficial mark lists.",
]

FAKE_TEMPLATES = [
    "SHOCKING: Secret documents reveal that {topic} is a hoax invented to control the public. Insiders say they will roll this out in {n} days and the media will stay silent.",
    "You will not believe what doctors are hiding about {topic}. This one trick, banned in {n} countries, supposedly reverses everything overnight without evidence.",
    "Breaking exclusive: a whistleblower claims {topic} contains a tracking device. Share this before they delete it. Officials are allegedly panicking behind closed doors.",
    "Miracle alert! A kitchen ingredient destroys {topic} instantly. Big companies hate this. Only {n} people were told the truth.",
    "Urgent warning: {topic} will be used to seize property next week. A leaked chart with the number {n} supposedly proves the plot.",
    "They do not want you to know that {topic} was staged. Hidden cameras allegedly caught actors, and {n} celebrities are involved.",
    "Explosive claim: scientists who questioned {topic} have vanished. A viral message says {n} laboratories already confessed in secret.",
    "Unbelievable footage shows {topic} melting on contact with water. Experts who disagree are called part of a cover-up affecting {n} cities.",
    "Forward this now: {topic} causes instant illness unless you buy an untested kit. The sender says {n} hospitals are hiding bodies.",
    "Scandal: a private club of elites designed {topic} to crash markets. The plan supposedly starts when the index hits {n}.",
    "Click before it is banned: {topic} is actually a weapon. Anonymous blogs list {n} supposed victims with no names or records.",
    "Must read: officials drank a toast after launching {topic}. A blurry photo is said to prove {n} times more harm than reported.",
    "Secret meeting minutes claim {topic} will replace cash in {n} hours. No government notice has been issued, which the post calls proof.",
    "Doctors hate this: a viral herb cures {topic} in one night. The post attacks vaccines and tells readers to ignore published trials.",
    "Red alert from a neighbour's relative: {topic} in drinking water will change behaviour. They cite a round number ({n}) instead of a study.",
]

REAL_TOPICS = [
    "seasonal influenza",
    "urban metro expansion",
    "coastal rainfall",
    "municipal water testing",
    "school meal programmes",
    "power grid maintenance",
    "crop insurance claims",
    "public hospital staffing",
    "air quality monitoring",
    "digital payments adoption",
    "cyclone preparedness",
    "university admissions",
    "highway safety audits",
    "food safety inspections",
    "wildlife corridor mapping",
]

FAKE_TOPICS = [
    "5G weather control",
    "microchip vaccines",
    "celebrity clone farms",
    "moon landing warehouses",
    "mind-control toothpaste",
    "fake eclipse machines",
    "secret immortality pills",
    "lizard officials",
    "staged satellite photos",
    "miracle bleach tonic",
    "hidden city under Delhi",
    "instant cancer fruit",
    "ATM freezing plot",
    "school textbook hypnotism",
    "airport spraying drones",
]

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


def build_seed_rows() -> list[dict]:
    rows: list[dict] = []
    n = 12
    for i, template in enumerate(REAL_TEMPLATES):
        for j, topic in enumerate(REAL_TOPICS):
            text = template.format(n=n + i + j, topic=topic, day=DAYS[(i + j) % len(DAYS)])
            title = f"Officials update public on {topic}"
            rows.append(
                {
                    "text": f"{title}. {text}",
                    "label": 0,
                    "source": "seed_real",
                }
            )
    for i, template in enumerate(FAKE_TEMPLATES):
        for j, topic in enumerate(FAKE_TOPICS):
            text = template.format(n=3 + i * 2 + j, topic=topic)
            title = f"EXCLUSIVE leak about {topic}"
            rows.append(
                {
                    "text": f"{title}! {text}",
                    "label": 1,
                    "source": "seed_fake",
                }
            )
    return rows
