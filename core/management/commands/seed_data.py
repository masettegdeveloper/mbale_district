"""
python manage.py seed_data

Populates the database with:
  - 3 constituencies (Bungokho North/South/Central)
  - Sub-counties, parishes, villages for each
  - All leader accounts (LCV chairman, Woman MP, 3 male MPs, LCIII/LCII/LCI chairs)
  - Sample notices, projects, petitions
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from core.models import (
    User, Constituency, SubCounty, Parish, Village,
    Notice, Project, Petition
)


GEO = {
    "Bungokho North": {
        "Bubulo": {
            "parishes": {
                "Bubulo Parish":   ["Bubulo A", "Bubulo B", "Nambozo"],
                "Busano Parish":   ["Busano", "Namwendwa", "Kizungu"],
            }
        },
        "Butebo": {
            "parishes": {
                "Butebo Parish":   ["Butebo Town", "Namatala", "Buwambo"],
                "Nalwire Parish":  ["Nalwire", "Bunagasi", "Nawangisa"],
            }
        },
        "Nawanjofu": {
            "parishes": {
                "Nawanjofu Parish": ["Nawanjofu", "Bumbo", "Nalugala"],
                "Bumumba Parish":   ["Bumumba", "Nakaloke", "Buteza"],
            }
        },
    },
    "Bungokho South": {
        "Busiu": {
            "parishes": {
                "Busiu Parish":    ["Busiu Central", "Busiu East", "Kirewa"],
                "Mutufu Parish":   ["Mutufu", "Namakwekwe", "Nandere"],
            }
        },
        "Bungokho": {
            "parishes": {
                "Bungokho Parish": ["Bungokho A", "Bungokho B", "Wanale"],
                "Nakaloke Parish": ["Nakaloke", "Lukhofu", "Bulago"],
            }
        },
        "Wanale": {
            "parishes": {
                "Wanale Parish":   ["Wanale Hill", "Muyembe", "Bufumbo"],
                "Bugema Parish":   ["Bugema", "Nalugugu", "Bumbobi"],
            }
        },
    },
    "Bungokho Central": {
        "Bubiita": {
            "parishes": {
                "Bubiita Parish":  ["Bubiita", "Namanyonyi", "Nalwire"],
                "Nampanga Parish": ["Nampanga", "Namabasa", "Bumwoni"],
            }
        },
        "Bumbobi": {
            "parishes": {
                "Bumbobi Parish":  ["Bumbobi Central", "Nakaloke West", "Buwagogo"],
                "Lwasso Parish":   ["Lwasso", "Nabweya", "Buwasa"],
            }
        },
        "Namatala": {
            "parishes": {
                "Namatala Parish": ["Namatala A", "Namatala B", "Nkoma"],
                "Kireka Parish":   ["Kireka", "Bumenya", "Bukyere"],
            }
        },
    },
}


class Command(BaseCommand):
    help = "Seed Mbale District database with geography and users"

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("Seeding Mbale District data..."))

        # ── Geography ─────────────────────────────────────────────────────────
        const_objs = {}
        for const_name, subcounties in GEO.items():
            const, _ = Constituency.objects.get_or_create(
                name=const_name,
                defaults={"description": f"One of three constituencies in Mbale District."}
            )
            const_objs[const_name] = const
            for sc_name, sc_data in subcounties.items():
                sc, _ = SubCounty.objects.get_or_create(name=sc_name, constituency=const)
                for parish_name, villages in sc_data["parishes"].items():
                    parish, _ = Parish.objects.get_or_create(name=parish_name, subcounty=sc)
                    for village_name in villages:
                        Village.objects.get_or_create(name=village_name, parish=parish)
        self.stdout.write(self.style.SUCCESS("  ✓ Geography created"))

        # ── Users ─────────────────────────────────────────────────────────────
        pw = make_password("mbale2025")

        def mkuser(username, first, last, role, email, phone, bio, const=None, sc=None, parish=None, village=None):
            u, created = User.objects.get_or_create(
                username=username,
                defaults=dict(
                    first_name=first, last_name=last, role=role,
                    email=email, phone=phone, bio=bio,
                    password=pw, is_active=True,
                    constituency=const, subcounty=sc,
                    parish=parish, village=village,
                )
            )
            if created:
                self.stdout.write(f"    + {role}: {first} {last}")
            return u

        # Admin
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser(
                username="admin", password="admin123",
                email="admin@mbale.go.ug",
                first_name="System", last_name="Admin",
                role="admin"
            )
            self.stdout.write("    + admin: System Admin")

        # LCV Chairman
        mkuser("lcv_mbale", "Peter", "Wafula", "lcv_chairman",
               "p.wafula@mbale.go.ug", "+256701000001",
               "LCV Chairman for Mbale District. Oversees all local government activities across the three constituencies.")

        # Woman MP – covers entire district
        mkuser("wmp_mbale", "Hon. Sarah", "Nabirye", "woman_mp",
               "s.nabirye@parliament.go.ug", "+256701000002",
               "Woman Member of Parliament for Mbale District. Elected by all voters in the district to represent women's interests in Parliament.")

        # 3 Male MPs – one per constituency
        north = const_objs["Bungokho North"]
        south = const_objs["Bungokho South"]
        central = const_objs["Bungokho Central"]

        mkuser("mp_north", "Hon. James", "Makweri", "male_mp",
               "j.makweri@parliament.go.ug", "+256701000003",
               "MP for Bungokho North Constituency. Focused on agricultural development and road infrastructure.", const=north)

        mkuser("mp_south", "Hon. David", "Waiswa", "male_mp",
               "d.waiswa@parliament.go.ug", "+256701000004",
               "MP for Bungokho South Constituency. Champion of education and healthcare access.", const=south)

        mkuser("mp_central", "Hon. Moses", "Mutoto", "male_mp",
               "m.mutoto@parliament.go.ug", "+256701000005",
               "MP for Bungokho Central Constituency. Focused on youth employment and trade.", const=central)

        # LCIII Chairmen (Sub-County)
        bubulo_sc = SubCounty.objects.get(name="Bubulo", constituency=north)
        busiu_sc  = SubCounty.objects.get(name="Busiu",  constituency=south)
        bubiita_sc= SubCounty.objects.get(name="Bubiita",constituency=central)

        mkuser("lciii_bubulo", "Godfrey", "Nabende", "lciii_chairman",
               "g.nabende@mbale.go.ug", "+256702000001",
               "LCIII Chairman for Bubulo Sub-County.", const=north, sc=bubulo_sc)

        mkuser("lciii_busiu", "Grace", "Nakhulo", "lciii_chairman",
               "g.nakhulo@mbale.go.ug", "+256702000002",
               "LCIII Chairman for Busiu Sub-County.", const=south, sc=busiu_sc)

        mkuser("lciii_bubiita", "Richard", "Wabwire", "lciii_chairman",
               "r.wabwire@mbale.go.ug", "+256702000003",
               "LCIII Chairman for Bubiita Sub-County.", const=central, sc=bubiita_sc)

        # LCII Chairmen (Parish)
        bubulo_parish = Parish.objects.get(name="Bubulo Parish", subcounty=bubulo_sc)
        busiu_parish  = Parish.objects.get(name="Busiu Parish",  subcounty=busiu_sc)
        bubiita_parish= Parish.objects.get(name="Bubiita Parish",subcounty=bubiita_sc)

        mkuser("lcii_bubulo", "Betty", "Naigaga", "lcii_chairman",
               "b.naigaga@mbale.go.ug", "+256703000001",
               "LCII Chairman for Bubulo Parish.",
               const=north, sc=bubulo_sc, parish=bubulo_parish)

        mkuser("lcii_busiu", "Emmanuel", "Wangolo", "lcii_chairman",
               "e.wangolo@mbale.go.ug", "+256703000002",
               "LCII Chairman for Busiu Parish.",
               const=south, sc=busiu_sc, parish=busiu_parish)

        mkuser("lcii_bubiita", "Agnes", "Nandede", "lcii_chairman",
               "a.nandede@mbale.go.ug", "+256703000003",
               "LCII Chairman for Bubiita Parish.",
               const=central, sc=bubiita_sc, parish=bubiita_parish)

        # LCI Chairmen (Village)
        bubulo_a = Village.objects.get(name="Bubulo A", parish=bubulo_parish)
        busiu_c  = Village.objects.get(name="Busiu Central", parish=busiu_parish)
        bubiita_v= Village.objects.get(name="Bubiita", parish=bubiita_parish)

        mkuser("lci_bubuloa", "John", "Masaba", "lci_chairman",
               "j.masaba@mbale.go.ug", "+256704000001",
               "LCI Chairman for Bubulo A Village.",
               const=north, sc=bubulo_sc, parish=bubulo_parish, village=bubulo_a)

        mkuser("lci_busiu", "Prossy", "Namukose", "lci_chairman",
               "p.namukose@mbale.go.ug", "+256704000002",
               "LCI Chairman for Busiu Central Village.",
               const=south, sc=busiu_sc, parish=busiu_parish, village=busiu_c)

        mkuser("lci_bubiita", "Isaac", "Wafula", "lci_chairman",
               "i.wafula@mbale.go.ug", "+256704000003",
               "LCI Chairman for Bubiita Village.",
               const=central, sc=bubiita_sc, parish=bubiita_parish, village=bubiita_v)

        # Citizens
        citizen1 = mkuser("citizen_alice", "Alice", "Nabiryo", "citizen",
               "alice@gmail.com", "+256705000001", "Resident of Mbale District.", const=south)
        mkuser("citizen_bob", "Bob", "Wamanga", "citizen",
               "bob@gmail.com", "+256705000002", "Resident of Mbale District.", const=north)

        self.stdout.write(self.style.SUCCESS("  ✓ Users created"))

        # ── Sample Notices ────────────────────────────────────────────────────
        lcv = User.objects.get(username="lcv_mbale")
        wmp = User.objects.get(username="wmp_mbale")
        mp_n = User.objects.get(username="mp_north")
        mp_s = User.objects.get(username="mp_south")
        mp_c = User.objects.get(username="mp_central")

        notices = [
            dict(author=lcv,  title="District Budget Meeting – July 2025",
                 body="All sub-county chairmen are invited to the quarterly district budget meeting on 15th July 2025 at the District Headquarters, Mbale. The meeting will review FY2024/25 budget performance and approve FY2025/26 allocations.",
                 constituency=None),
            dict(author=wmp,  title="Women's Empowerment Fund Applications Open",
                 body="The Women's Empowerment Fund for FY2025/26 is now accepting applications. Women groups across all three constituencies are encouraged to apply for grants of up to UGX 5,000,000 for income-generating projects.",
                 constituency=None),
            dict(author=mp_n, title="Bungokho North Road Rehabilitation – Community Notice",
                 body="Works on the Bubulo–Butebo road are commencing next week. Residents are advised to use alternative routes. The project is funded under the Uganda Road Fund and will be completed by December 2025.",
                 constituency=north),
            dict(author=mp_s, title="Free Medical Camp – Busiu Health Centre IV",
                 body="A free medical camp will be held at Busiu Health Centre IV on 20th July 2025. Services include malaria testing, maternal health check-ups, and immunization. All Bungokho South residents are welcome.",
                 constituency=south),
            dict(author=mp_c, title="Bungokho Central Youth Skills Training",
                 body="Registration is open for the Youth Skills Training Programme at Namatala Vocational Institute. Courses available: carpentry, tailoring, welding. Funded by the Youth Livelihood Programme.",
                 constituency=central),
        ]
        for nd in notices:
            Notice.objects.get_or_create(title=nd["title"], defaults={
                "author": nd["author"], "body": nd["body"], "constituency": nd["constituency"]
            })
        self.stdout.write(self.style.SUCCESS("  ✓ Notices created"))

        # ── Sample Projects ───────────────────────────────────────────────────
        projects = [
            dict(author=mp_n, title="Bubulo–Butebo Road Rehabilitation",
                 description="Rehabilitation of 12km of the Bubulo-Butebo road to bitumen standard. Includes drainage improvement and bridge repair at River Lwakhakha crossing.",
                 status="ongoing", budget=850000000, start_date="2025-03-01", end_date="2025-12-31",
                 constituency=north, subcounty=bubulo_sc),
            dict(author=mp_s, title="Busiu Health Centre IV Extension",
                 description="Construction of a new maternity ward and laboratory at Busiu Health Centre IV. Capacity will increase from 50 to 120 beds.",
                 status="ongoing", budget=420000000, start_date="2025-01-15", end_date="2025-09-30",
                 constituency=south, subcounty=busiu_sc),
            dict(author=mp_c, title="Namatala Valley Irrigation Scheme",
                 description="Installation of a solar-powered irrigation system to serve 200 acres of farmland in the Namatala Valley. Targeted to benefit 350 smallholder farmers.",
                 status="planned", budget=620000000, start_date="2025-09-01", end_date="2026-06-30",
                 constituency=central, subcounty=bubiita_sc),
            dict(author=wmp, title="Girls Education Bursary Programme",
                 description="District-wide bursary programme supporting 500 girls from vulnerable households to access secondary education. Covers school fees, uniforms and scholastic materials.",
                 status="ongoing", budget=200000000, start_date="2025-02-01", end_date="2026-01-31",
                 constituency=None, subcounty=None),
            dict(author=lcv, title="District Administration Block Renovation",
                 description="Complete renovation of the Mbale District administration offices including roof replacement, electrical rewiring, plumbing overhaul and office furniture.",
                 status="completed", budget=180000000, start_date="2024-10-01", end_date="2025-04-30",
                 constituency=None, subcounty=None),
            dict(author=mp_n, title="Nawanjofu Primary School Classrooms",
                 description="Construction of 4 new permanent classroom blocks at Nawanjofu Primary School to reduce class sizes and improve learning conditions.",
                 status="planned", budget=95000000, start_date="2025-10-01", end_date="2026-04-30",
                 constituency=north, subcounty=None),
        ]
        for pd in projects:
            Project.objects.get_or_create(title=pd["title"], defaults={
                "author": pd["author"], "description": pd["description"],
                "status": pd["status"], "budget": pd["budget"],
                "start_date": pd["start_date"], "end_date": pd["end_date"],
                "constituency": pd.get("constituency"), "subcounty": pd.get("subcounty"),
            })
        self.stdout.write(self.style.SUCCESS("  ✓ Projects created"))

        # ── Sample Petitions ──────────────────────────────────────────────────
        petitions = [
            dict(submitter=citizen1,
                 title="Poor Road Condition in Nakaloke Parish",
                 body="The murram road connecting Nakaloke to Busiu trading centre has become completely impassable during the rainy season. Bodaboda riders charge double and produce rots before reaching markets. We request urgent grading and gravelling.",
                 status="reviewed", constituency=south,
                 response="Thank you for raising this concern. I have forwarded the petition to the Uganda National Roads Authority (UNRA) and the District Roads Committee for assessment. Works are expected to commence in Q3 2025."),
            dict(submitter=citizen1,
                 title="Request for Borehole in Bubulo A Village",
                 body="Bubulo A village has over 400 households that walk 3km to access clean water. The elderly, children and pregnant women are most affected. We request a borehole be drilled in the village centre.",
                 status="open", constituency=north, response=""),
        ]
        for pd in petitions:
            Petition.objects.get_or_create(title=pd["title"], defaults={
                "submitter": pd["submitter"], "body": pd["body"],
                "status": pd["status"], "constituency": pd["constituency"],
                "response": pd["response"],
            })
        self.stdout.write(self.style.SUCCESS("  ✓ Petitions created"))

        self.stdout.write(self.style.SUCCESS("\n✅ All data seeded successfully!"))
        self.stdout.write(self.style.WARNING("\nLogin credentials (password: mbale2025):"))
        self.stdout.write("  admin         → admin123  (superuser)")
        self.stdout.write("  lcv_mbale     → LCV Chairman (district-wide)")
        self.stdout.write("  wmp_mbale     → Woman MP (district-wide)")
        self.stdout.write("  mp_north      → Male MP Bungokho North")
        self.stdout.write("  mp_south      → Male MP Bungokho South")
        self.stdout.write("  mp_central    → Male MP Bungokho Central")
        self.stdout.write("  lciii_bubulo  → Sub-County Chair")
        self.stdout.write("  lcii_bubulo   → Parish Chair")
        self.stdout.write("  lci_bubuloa   → Village Chair")
        self.stdout.write("  citizen_alice → Citizen")
