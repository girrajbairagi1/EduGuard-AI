
from copy import deepcopy
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from backend.routes.auth_routes import require_roles


router = APIRouter(
    prefix="/opportunities",
    tags=["Real Opportunities"],
)

CATALOGUE_CHECKED_ON = "2026-12-10"


# ---------------------------------------------------------
# OFFICIAL INTERNSHIP CATALOGUE
# ---------------------------------------------------------

INTERNSHIPS = [
    {
        "id": "MOEF-WINTER-2026",
        "title": "MoEF&CC Winter Internship Programme 2026-27",
        "organization": "Ministry of Environment, Forest and Climate Change",
        "location": "India - Ministry divisions and listed regional offices",
        "work_mode": "As specified by the Ministry",
        "disciplines": [
            "Environmental Science",
            "Environmental Engineering",
            "Civil Engineering",
            "Geography",
            "GIS",
            "Botany",
            "Zoology",
            "Chemistry",
            "Biotechnology",
            "Mechanical Engineering",
            "Computer-related applicants should verify discipline fit",
        ],
        "application_open": "2026-12-07",
        "deadline": "2026-12-18",
        "start_date": "2027-01-01",
        "end_date": "2027-03-31",
        "stipend": "Not specified in the published winter-session notice",
        "eligibility": (
            "For students pursuing graduation, post-graduation or research "
            "programmes. Check official discipline requirements."
        ),
        "apply_url": "https://portals.moef.gov.in/internship/",
        "source_url": "https://portals.moef.gov.in/internship/",
        "source_document": (
            "https://portals.moef.gov.in/internship/storage/"
            "internship_document/orders/"
            "order-internship-2026-winter-session-compressed_1796638914.pdf"
        ),
        "source_name": "Official MoEF&CC Internship Portal",
        "source_checked_on": CATALOGUE_CHECKED_ON,
        "listing_type": "specific_official_notice",
        "status": "Open - verify eligibility on official portal",
    },

    {
        "id": "IITB-ASC-SOFTWARE-2026",
        "title": "Software Developer Intern - Application Software Centre",
        "organization": "Indian Institute of Technology Bombay",
        "location": "Mumbai, Maharashtra",
        "work_mode": "On-site",
        "disciplines": ["Computer Science", "Information Technology", "Engineering", "MCA", "MSc Computer Science"],
        "deadline": "2026-12-25",
        "stipend": "INR 30,200 per month",
        "eligibility": "BE/BTech in any discipline or MCA/MSc CS/IT, with at least 60% or equivalent. Selection includes an assignment. Check the official notice for appointment conditions.",
        "apply_url": "https://forms.gle/CE11i3JctZfw1yXv6",
        "source_url": "https://www.iitb.ac.in/sites/default/files/2026-12/Circular%20for%20ASC%20Software%20Developer%20Intern.pdf",
        "source_document": "https://www.iitb.ac.in/sites/default/files/2026-12/Circular%20for%20ASC%20Software%20Developer%20Intern.pdf",
        "source_name": "IIT Bombay official recruitment circular",
        "source_checked_on": CATALOGUE_CHECKED_ON,
        "listing_type": "specific_official_notice",
        "status": "Open - verify eligibility on official notice"
    },
    {
        "id": "SVNIT-ISEA-INTERNSHIP-2027",
        "title": "Information Security Education and Awareness Internship",
        "organization": "Sardar Vallabhbhai National Institute of Technology, Surat",
        "location": "Surat, Gujarat",
        "work_mode": "Hybrid - first two months require physical attendance",
        "disciplines": ["Computer Science", "Information Technology", "Related Engineering Branches", "ME", "MTech"],
        "deadline": "2026-12-25",
        "stipend": "INR 10,000 per month for the first two months",
        "eligibility": "Fourth-year BE/BTech students in CS/IT or related branches, and second-year ME/MTech students. SVNIT students are not eligible. Check the official advertisement for full conditions.",
        "apply_url": "https://faas.isea.app/formview/SVNITIntershipJan2027",
        "source_url": "https://www.svnit.ac.in/Data/jobs/2026/December/ADVERTISEMENT%20FOR%20INTERNSHIP.pdf",
        "source_document": "https://www.svnit.ac.in/Data/jobs/2026/December/ADVERTISEMENT%20FOR%20INTERNSHIP.pdf",
        "source_name": "SVNIT official internship advertisement",
        "source_checked_on": CATALOGUE_CHECKED_ON,
        "listing_type": "specific_official_notice",
        "status": "Open - verify eligibility on official notice"
    },
    {
        "id": "FSSAI-INTERNSHIP-JAN-2027",
        "title": "FSSAI Internship Programme - January 2027",
        "organization": "Food Safety and Standards Authority of India",
        "location": "As specified in the official internship notice",
        "work_mode": "As specified by FSSAI",
        "disciplines": ["Computer Science", "Information Technology", "BTech", "Food Technology", "Other disciplines listed in the notice"],
        "deadline": "2026-12-23",
        "stipend": "INR 10,000 total for the internship period, subject to performance",
        "eligibility": "BTech CSE/IT applicants must be in the third or fourth year. Other disciplines have separate eligibility conditions. Institute NOC is required at joining. Check the official circular.",
        "apply_url": "https://fssai.gov.in/",
        "source_url": "https://fssai.gov.in/docs/footer/internship/Circular%20Eng%20Dt%2010.12.2026.pdf",
        "source_document": "https://fssai.gov.in/docs/footer/internship/Circular%20Eng%20Dt%2010.12.2026.pdf",
        "source_name": "FSSAI official internship circular",
        "source_checked_on": CATALOGUE_CHECKED_ON,
        "listing_type": "specific_official_notice",
        "status": "Open - verify application instructions on official notice"
    },
]

INTERNSHIP_DIRECTORIES = [
    {
        "id": "AICTE-INTERNSHIP-DIRECTORY",
        "name": "AICTE National Internship Portal",
        "description": (
            "Official internship discovery portal. Check individual "
            "listings, deadlines and eligibility on the portal."
        ),
        "url": "https://internship.aicte-india.org/",
        "source_name": "AICTE",
        "source_checked_on": CATALOGUE_CHECKED_ON,
        "listing_type": "official_directory",
        "status": "Visit portal for current listings",
    },
    {
        "id": "NCS-OPPORTUNITIES",
        "name": "National Career Service",
        "description": (
            "Government career and opportunity portal. Verify employer "
            "and application details before applying."
        ),
        "url": "https://www.ncs.gov.in/",
        "source_name": "Ministry of Labour and Employment",
        "source_checked_on": CATALOGUE_CHECKED_ON,
        "listing_type": "official_directory",
        "status": "Visit portal for current listings",
    },
]


# ---------------------------------------------------------
# OFFICIAL SCHOLARSHIP CATALOGUE
# ---------------------------------------------------------

SCHOLARSHIPS = [
    {
        "id": "NSP-AICTE-SWANATH-DEGREE-2026",
        "name": "AICTE Swanath Scholarship Scheme (Technical Degree)",
        "region": "All India",
        "category_tags": ["Welfare-based", "Technical Degree"],
        "eligibility_note": (
            "For eligible students under the Swanath scheme. "
            "Check official scheme specifications and qualifying categories."
        ),
        "academic_year": "2026-27",
        "application_deadline": "2026-12-31",
        "application_status": "Open according to NSP listing",
        "apply_url": "https://scholarships.gov.in/",
        "source_url": "https://scholarships.gov.in/All-Scholarships",
        "source_name": "National Scholarship Portal / AICTE",
        "source_checked_on": CATALOGUE_CHECKED_ON,
    },
    {
        "id": "NSP-AICTE-PRAGATI-DEGREE-2026",
        "name": "AICTE Pragati Scholarship Scheme for Girl Students (Technical Degree)",
        "region": "All India",
        "category_tags": ["Girl students", "Technical Degree", "Merit-based"],
        "eligibility_note": (
            "For eligible girl students in technical degree programmes. "
            "Check admission, income and other official conditions."
        ),
        "academic_year": "2026-27",
        "application_deadline": "2026-12-31",
        "application_status": "Open according to NSP listing",
        "apply_url": "https://scholarships.gov.in/",
        "source_url": "https://scholarships.gov.in/All-Scholarships",
        "source_name": "National Scholarship Portal / AICTE",
        "source_checked_on": CATALOGUE_CHECKED_ON,
    },
    {
        "id": "NSP-AICTE-SAKSHAM-DEGREE-2026",
        "name": "AICTE Saksham Scholarship Scheme (Technical Degree)",
        "region": "All India",
        "category_tags": ["Specially abled students", "Technical Degree"],
        "eligibility_note": (
            "For eligible specially abled students in technical degree "
            "programmes. Verify disability and other qualifying conditions."
        ),
        "academic_year": "2026-27",
        "application_deadline": "2026-12-31",
        "application_status": "Open according to NSP listing",
        "apply_url": "https://scholarships.gov.in/",
        "source_url": "https://scholarships.gov.in/All-Scholarships",
        "source_name": "National Scholarship Portal / AICTE",
        "source_checked_on": CATALOGUE_CHECKED_ON,
    },
    {
        "id": "NSP-PM-YASASVI-COLLEGE-2026",
        "name": "PM YASASVI - Top Class Education in College",
        "region": "All India",
        "category_tags": ["OBC", "EBC", "DNT", "College"],
        "eligibility_note": (
            "For eligible OBC, EBC and DNT students admitted to eligible "
            "institutions. Check current official scheme guidelines."
        ),
        "academic_year": "2026-27",
        "application_deadline": "2026-12-31",
        "application_status": "Open according to NSP listing",
        "apply_url": "https://scholarships.gov.in/",
        "source_url": "https://scholarships.gov.in/All-Scholarships",
        "source_name": "National Scholarship Portal",
        "source_checked_on": CATALOGUE_CHECKED_ON,
    },
    {
        "id": "MP-OBC-POST-MATRIC",
        "name": "Madhya Pradesh Backward Class Post-Matric Scholarship",
        "region": "Madhya Pradesh",
        "category_tags": ["OBC", "Post-Matric", "State Scheme"],
        "eligibility_note": (
            "The MP government scheme page describes MP domicile, OBC "
            "category, 75% attendance and annual parental income below "
            "Rs. 3 lakh. Source page last updated in 2022; verify current rules."
        ),
        "academic_year": "Check current academic year on portal",
        "application_deadline": None,
        "application_status": "Check current application window",
        "apply_url": "https://scholarshipportal.mp.nic.in/",
        "source_url": (
            "https://cmhelpline.mp.gov.in/Schmedetail.aspx?Schemeid=950"
        ),
        "source_name": "MP Government CM Helpline Scheme Directory",
        "source_last_updated": "2022-11-22",
        "source_checked_on": CATALOGUE_CHECKED_ON,
    },
]


# ---------------------------------------------------------
# COMMON HELPERS
# ---------------------------------------------------------

def get_status(deadline: Optional[str]) -> str:
    if not deadline:
        return "Check official portal"

    deadline_date = date.fromisoformat(deadline)
    remaining_days = (deadline_date - date.today()).days

    if remaining_days < 0:
        return "Deadline passed"

    if remaining_days == 0:
        return "Last date today"

    if remaining_days <= 7:
        return "Closing soon"

    return "Open"


def enrich_record(item: dict, deadline_field: str) -> dict:
    record = deepcopy(item)
    record["current_status"] = get_status(record.get(deadline_field))
    record["days_remaining"] = None

    deadline = record.get(deadline_field)
    if deadline:
        record["days_remaining"] = (
            date.fromisoformat(deadline) - date.today()
        ).days

    return record


SEARCH_SYNONYMS = [
    ("ai", "artificial intelligence"),
    ("ml", "machine learning"),
    ("python", "python programming"),
    ("software", "software development", "coding", "programming"),
    ("web", "web development", "frontend", "backend", "full stack"),
    ("frontend", "front end", "ui development"),
    ("backend", "back end", "api development"),
    ("remote", "work from home", "wfh"),
    ("data analyst", "data analytics", "data analysis"),
    ("cyber security", "cybersecurity", "information security"),
    ("internship", "intern", "trainee"),
    ("stipend", "paid internship", "paid"),
    ("obc", "other backward classes", "backward class"),
    ("sc", "scheduled caste"),
    ("st", "scheduled tribe"),
    ("ews", "economically weaker section"),
    ("post matric", "post-matric", "postmatric"),
    ("merit", "merit based", "academic excellence"),
    ("scholarship", "financial aid", "education assistance"),
    ("bhopal", "madhya pradesh", "mp"),
]

def _normalise_search_text(value: str) -> str:
    value = str(value or "").lower()
    return " ".join(
        "".join(ch if ch.isalnum() else " " for ch in value).split()
    )

def matches_keyword(value: str, keyword: Optional[str]) -> bool:
    if not keyword:
        return True

    text = _normalise_search_text(value)
    query = _normalise_search_text(keyword)

    if not query:
        return True

    if query in text:
        return True

    query_words = set(query.split())
    search_terms = set(query_words)

    for group in SEARCH_SYNONYMS:
        normalised_group = [_normalise_search_text(term) for term in group]

        # Expand when the user's query contains an alias or a full phrase.
        if any(
            term == query or term in query_words or query in term
            for term in normalised_group
        ):
            search_terms.update(normalised_group)

    return any(term and term in text for term in search_terms)


# ---------------------------------------------------------
# INTERNSHIP APIs
# ---------------------------------------------------------

@router.get("/internships")
def get_internships(
    keyword: Optional[str] = Query(default=None, max_length=100),
    discipline: Optional[str] = Query(default=None, max_length=100),
    status: Optional[str] = Query(default=None, max_length=40),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    records = [
        enrich_record(item, "deadline")
        for item in INTERNSHIPS
    ]

    if keyword:
        records = [
            item for item in records
            if matches_keyword(
                " ".join([
                    str(item.get("title", "")),
                    str(item.get("organization", "")),
                    str(item.get("location", "")),
                    str(item.get("eligibility", "")),
                    str(item.get("stipend", "")),
                    str(item.get("status", "")),
                    " ".join(item.get("disciplines", [])),
                ]),
                keyword,
            )
        ]

    if discipline:
        records = [
            item for item in records
            if any(
                discipline.lower() in value.lower()
                for value in item["disciplines"]
            )
        ]

    if status:
        records = [
            item for item in records
            if status.lower() in item["current_status"].lower()
        ]

    total = len(records)
    start = (page - 1) * page_size

    return {
        "count": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
        "catalogue_checked_on": CATALOGUE_CHECKED_ON,
        "live_api_connected": False,
        "notice": (
            "Official-source catalogue snapshot, not a live feed. "
            "Always confirm status and eligibility on the official portal."
        ),
        "internships": records[start:start + page_size],
        "official_directories": [
              item for item in INTERNSHIP_DIRECTORIES
              if not keyword or matches_keyword(
                  " ".join([
                      item.get("name", ""),
                      item.get("description", ""),
                      item.get("source_name", ""),
                      item.get("status", ""),
                  ]),
                  keyword,
              )
          ],
    }


@router.get("/internships/{opportunity_id}")
def get_internship_detail(opportunity_id: str):
    for item in INTERNSHIPS:
        if item["id"] == opportunity_id:
            return enrich_record(item, "deadline")

    raise HTTPException(status_code=404, detail="Internship not found")


# ---------------------------------------------------------
# SCHOLARSHIP APIs
# ---------------------------------------------------------

@router.get("/scholarships")
def get_scholarships(
    region: Optional[str] = Query(default=None, max_length=50),
    category: Optional[str] = Query(default=None, max_length=50),
    keyword: Optional[str] = Query(default=None, max_length=100),
    status: Optional[str] = Query(default=None, max_length=40),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    records = [
        enrich_record(item, "application_deadline")
        for item in SCHOLARSHIPS
    ]

    if region:
        records = [
            item for item in records
            if matches_keyword(item["region"], region)
        ]

    if category:
        records = [
            item for item in records
            if any(
                category.lower() in tag.lower()
                for tag in item["category_tags"]
            )
        ]

    if keyword:
        records = [
            item for item in records
            if matches_keyword(
                " ".join([
                    str(item.get("name", "")),
                    str(item.get("region", "")),
                    " ".join(item.get("category_tags", [])),
                    str(item.get("eligibility_note", "")),
                    str(item.get("academic_year", "")),
                    str(item.get("application_status", "")),
                ]),
                keyword,
            )
        ]

    if status:
        records = [
            item for item in records
            if status.lower() in item["current_status"].lower()
        ]

    total = len(records)
    start = (page - 1) * page_size

    return {
        "count": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
        "catalogue_checked_on": CATALOGUE_CHECKED_ON,
        "live_api_connected": False,
        "notice": (
            "Eligibility information is indicative. Verify current rules, "
            "documents, institution requirements and deadlines on the "
            "official scheme portal before applying."
        ),
        "scholarships": records[start:start + page_size],
    }


@router.get("/scholarships/{scholarship_id}")
def get_scholarship_detail(scholarship_id: str):
    for item in SCHOLARSHIPS:
        if item["id"] == scholarship_id:
            return enrich_record(item, "application_deadline")

    raise HTTPException(status_code=404, detail="Scholarship not found")


# ---------------------------------------------------------
# DASHBOARD SUMMARY API
# ---------------------------------------------------------

@router.get("/summary")
def get_opportunity_summary():
    internships = [
        enrich_record(item, "deadline")
        for item in INTERNSHIPS
    ]

    scholarships = [
        enrich_record(item, "application_deadline")
        for item in SCHOLARSHIPS
    ]

    def count_status(records, value):
        return sum(
            1 for item in records
            if item["current_status"] == value
        )

    return {
        "catalogue_checked_on": CATALOGUE_CHECKED_ON,
        "live_api_connected": False,
        "internships": {
            "total": len(internships),
            "open": count_status(internships, "Open"),
            "closing_soon": count_status(internships, "Closing soon"),
            "expired": count_status(internships, "Deadline passed"),
            "official_directories": len(INTERNSHIP_DIRECTORIES),
        },
        "scholarships": {
            "total": len(scholarships),
            "open": count_status(scholarships, "Open"),
            "closing_soon": count_status(scholarships, "Closing soon"),
            "expired": count_status(scholarships, "Deadline passed"),
        },
        "disclaimer": (
            "This catalogue is not a live government API. "
            "Users must verify eligibility and application status "
            "on the official source before applying."
        ),
    }
