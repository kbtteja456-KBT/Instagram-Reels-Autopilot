"""Season 2 Curriculum (Day 31+): How Computers, Apps & Operating Systems Work — Visualized.

Runs automatically after all 60 Season 1 Top-Company DSA Reels are published.
Uses the exact same single-voice Gemini Charon Telugu-English narration style
and MiniMax-H3 6-column Shot Table & T2VA/Ref2VA prompt builder.
"""

from typing import Any, Dict, List
from pydantic import BaseModel, Field

from backend.app.dsa.h3_skill import build_dsa_h3_prompts, build_dsa_shot_table
from backend.app.dsa.models import DSABeatSpec, DSAShotRow
from backend.app.providers.video.minimax_h3 import H3ScenePrompt


class Season2TopicPackage(BaseModel):
    topic_index: int  # 61..80
    slot_day: int     # 31..40
    slot_number: int  # 1 (07:00 IST) or 2 (18:00 IST)
    category: str     # Computer Internals, Operating Systems, How Apps Work, Everyday Tech
    title: str
    hook_summary: str
    flow_nodes: List[str] = Field(default_factory=list)
    instagram_caption: str = ""
    beats: List[DSABeatSpec] = Field(default_factory=list)
    shot_table: List[DSAShotRow] = Field(default_factory=list)
    h3_prompts: List[H3ScenePrompt] = Field(default_factory=list)


_RAW_SEASON2_TOPICS: List[Dict[str, Any]] = [
    # DAY 31 — Computer Internals
    {
        "topic_index": 61, "category": "Computer Internals",
        "title": "How CPU, RAM & SSD Work Together",
        "nodes": ["SSD (Storage)", "RAM (Desk)", "CPU (Brain)", "Screen"],
        "hook": "Meeru app icon click cheyyagane laptop lopala CPU, RAM, and SSD ela work avthayo 60 seconds lo chuddham!",
        "myth": "RAM ekkuva unte speed increase avtundhi ani anukuntaru — kani RAM anedhi kevalam working desk matrame, brain kadhu!",
        "core": "SSD anedhi big cupboard (slow), RAM anedhi study desk (fast), and CPU anedhi mee brain (ultra fast calculation)!",
        "step": "App click cheyyagane SSD nunchi files RAM loki load avthayi. Akkadi nunchi CPU instructions execute chesi screen meedha chupisthundhi!",
    },
    {
        "topic_index": 62, "category": "Computer Internals",
        "title": "How Binary (0 & 1) Becomes Photos & Videos",
        "nodes": ["Transistor Off/On", "0 & 1 Bits", "Bytes / RGB", "HD Video"],
        "hook": "Computer ki kevalam 0 and 1 matrame telusu — mari aa 0s and 1s colourful photos and reels ga ela maruthayi?",
        "myth": "Computer lopala chinnaga Telugu leda English letters store avthayi anukokandi — motham electric switches matrame!",
        "core": "Off ante 0, On ante 1. Moodu numbers Red, Green, Blue kalipithe oka single pixel colour form avtundhi!",
        "step": "Millions of pixels kalipithe oka photo, and seconds ki 30 photos fast ga run chesthe meeru chusthunna ee video!",
    },
    # DAY 32 — Computer Internals
    {
        "topic_index": 63, "category": "Computer Internals",
        "title": "CPU Cache (L1, L2, L3) — Secret of Speed",
        "nodes": ["CPU Core", "L1 (1 ns)", "L2/L3 Cache", "RAM (100 ns)"],
        "hook": "RAM fast ga unna kuda CPU direct RAM ni endhuku adagadhu? L1, L2, L3 Cache magic chuddham!",
        "myth": "CPU anni files direct RAM nunchi chaduvuthundhi anukuntaru — kani CPU speed ki RAM 100 times slow!",
        "core": "Oka chef fridge ki vellakunda stove pakkane salt, oil pettukunnatte, CPU frequent data ni L1 cache lo pettukuntundhi!",
        "step": "First L1 check chesthundhi (1 nanosecond), lekapothe L2/L3, chivariki matrame RAM ki velthundhi — idhe laptop speed secret!",
    },
    {
        "topic_index": 64, "category": "Computer Internals",
        "title": "CPU vs GPU — Why AI Needs GPUs",
        "nodes": ["CPU (Few Fast Cores)", "GPU (1000s Cores)", "Parallel Math", "AI / Gaming"],
        "hook": "Normal laptop CPU kante GPU AI training and games lo 100 times faster endhuku untundho telusa?",
        "myth": "GPU ante kevalam gaming graphics kosam matrame anukuntaru — kani ChatGPT lanti AI kuda GPU meedhe run avtundhi!",
        "core": "CPU lo konni super-fast engineers okkoka complex task chestharu; GPU lo thousands of workers okesari simple math chestharu!",
        "step": "Video rendering, 3D frames, and AI matrix multiplications anni parallel ga run ayyi seconds lo finish avthayi!",
    },
    # DAY 33 — Operating Systems
    {
        "topic_index": 65, "category": "Operating Systems",
        "title": "What an Operating System (OS) Actually Does",
        "nodes": ["Apps (IG/Chrome)", "OS Kernel", "Hardware Driver", "CPU / RAM"],
        "hook": "Windows, macOS, Linux, Android — ee Operating System lekapothe meeru okka app kuda open cheyyaleru, endhuko telusa?",
        "myth": "App direct ga mee phone speaker leda camera control chesthundhi anukuntaru — kani security kosam adhi allowed kadhu!",
        "core": "OS anedhi hotel manager laga: apps request chesthay, OS safe ga CPU, RAM, and battery allocate chesthundhi!",
        "step": "User Mode lo apps safe ga run avthayi; Hardware access kavali ante System Call tho Kernel Mode ki request pampali!",
    },
    {
        "topic_index": 66, "category": "Operating Systems",
        "title": "Process vs Thread — Multitasking Explained",
        "nodes": ["Browser Process", "Tab Thread 1", "Audio Thread 2", "Shared RAM"],
        "hook": "Chrome lo oka tab lo YouTube music vinthu, inkoka tab lo code rasetappudu crash avvakunda ela nadusthundhi?",
        "myth": "Process and Thread renduu okate anukuntaru — kani oka Process lopala chala Threads share chesi work chesthayi!",
        "core": "Process anedhi separate house (own memory). Thread anedhi aa house lopala separate family members sharing kitchen!",
        "step": "Chrome tabs separate processes kabatti oka tab crash aina migatha tabs safe ga continue avthayi!",
    },
    # DAY 34 — Operating Systems
    {
        "topic_index": 67, "category": "Operating Systems",
        "title": "CPU Scheduling — How 1 Core Runs 50 Apps",
        "nodes": ["App Queue", "Round Robin", "Time Slice (ms)", "Context Switch"],
        "hook": "Spotify, Chrome, WhatsApp okesari run avthunnayi — mari CPU core okka kshanam lo okkate task chesthe magic enti?",
        "myth": "Oka core nijanga okesari 50 apps run chesthundhi anukuntaru — adhi super-fast illusion matrame!",
        "core": "OS Round Robin timer tho prathi app ki konni milliseconds time isthundhi, tarvata next app ki switch avtundhi!",
        "step": "Context Switch microseconds lo jarugutundhi kabatti manaku anni apps smooth ga parallel run avthunattu anipisthundhi!",
    },
    {
        "topic_index": 68, "category": "Operating Systems",
        "title": "Virtual Memory & Paging (Never Run Out of RAM)",
        "nodes": ["App Virtual Addr", "Page Table", "Physical RAM", "SSD Swap"],
        "hook": "8 GB RAM laptop lo 12 GB games and apps open chesina crash avvakunda ela open avthayo telusa?",
        "myth": "RAM full avvagane app close avtundhi anukuntaru — OS secretly Virtual Memory use chesthundhi!",
        "core": "OS prathi app ki fake unlimited memory chupisthundhi, kani active pages matrame real RAM lo petti rest SSD swap lo dachutundhi!",
        "step": "Page Fault vachinappudu OS SSD nunchi needed page ni RAM loki load chesthundhi — idhe ekkuva ayithe laptop slow avtundhi!",
    },
    # DAY 35 — Operating Systems
    {
        "topic_index": 69, "category": "Operating Systems",
        "title": "Deadlock — When Apps Freeze Forever",
        "nodes": ["App A Holds Lock 1", "Waits for Lock 2", "App B Holds Lock 2", "Frozen Loop"],
        "hook": "Konni sarlu app completely hang ayyi loading circle tiruguthune untundhi — aa OS bug pere Deadlock!",
        "myth": "Deadlock ante internet slow leda virus anukuntaru — kani idhi rendu tasks wait chesi freeze ayye logic trap!",
        "core": "Oka iruku bridge meedha rendu cars opposite nunchi vachi, okallani okallu back povali ani wait chesthunatte!",
        "step": "Consistent lock ordering leda timeout pedithe deadlock prevent ayyi apps smooth ga recover avthayi!",
    },
    {
        "topic_index": 70, "category": "Operating Systems",
        "title": "How File Delete Works (Recycle Bin Secret)",
        "nodes": ["Folder Name", "Inode Pointer", "Disk Blocks", "Marked Free"],
        "hook": "10 GB movie delete cheyyagane 1 second lo vanish avtundhi — kani copy cheyyataniki 2 minutes paduthundhi, endhuku?",
        "myth": "Delete cheyyagane hard disk nunchi movie data vanish avtundhi anukuntaru — adhi nijam kadhu!",
        "core": "OS book index page lo chapter name scratch chesinattu, kevalam pointer entry ni 'free' ga mark chesthundhi!",
        "step": "Kotha files overwrite chese varaku old data disk lo untundhi — andhuke data recovery software work avtundhi!",
    },
    # DAY 36 — How Apps Work
    {
        "topic_index": 71, "category": "How Apps Work",
        "title": "How Instagram / Swiggy App Works (API Flow)",
        "nodes": ["Mobile UI", "REST API", "Backend Server", "Database"],
        "hook": "Swiggy lo 'Order Now' click cheyyagane 2 seconds lo order confirm avtundhi — back-end lo em jaruguthundho chuddham!",
        "myth": "Phone lo unna app lopale anni hotels and orders data store ayyi untundhi anukokandi!",
        "core": "Mobile app oka waiter laga: mee order (JSON) Backend server ki API dwara pampisthundhi!",
        "step": "Backend payment check chesi, Database lo save chesi, restaurant ki alert pampi meeku success screen chupisthundhi!",
    },
    {
        "topic_index": 72, "category": "How Apps Work",
        "title": "What Happens When You Type google.com (DNS)",
        "nodes": ["Browser URL", "DNS Phonebook", "IP Address", "Web Server"],
        "hook": "Browser lo google.com type chesi Enter kottagane 1 second lo page open avtundhi — lopala DNS em chesthundhi?",
        "myth": "Servers ki names tho direct connection avtundhi anukuntaru — computers ki kevalam IP numbers matrame telusu!",
        "core": "DNS anedhi internet phonebook! Name isthe exact server IP address tirigi isthundhi.",
        "step": "Browser aa IP ki request pampi HTML, CSS, JavaScript files download chesi page draw chesthundhi!",
    },
    # DAY 37 — How Apps Work
    {
        "topic_index": 73, "category": "How Apps Work",
        "title": "How HTTPS Lock Icon Protects Your Password",
        "nodes": ["Client Hello", "TLS Certificate", "Shared Secret Key", "Encrypted Data"],
        "hook": "Public Wi-Fi lo password type chesina hackers chudalekapovataniki browser lo ee HTTPS lock icon ela work avtundhi?",
        "myth": "HTTPS website slow avtundhi leda just design icon anukokandi — idhi bank-level security shield!",
        "core": "Public/Private key cryptography tho mee phone and server oka secret lock code create chesukuntayi!",
        "step": "Data travel ayyeppudu hackers ki gibberish symbols matrame kanipisthayi — server matrame unlock cheyyagaladhu!",
    },
    {
        "topic_index": 74, "category": "How Apps Work",
        "title": "How Caching & CDN Make Apps Load Instantly",
        "nodes": ["User (India)", "Nearest CDN Edge", "Redis Cache", "Main Origin DB"],
        "hook": "Netflix America lo host aina kuda India lo 1 second lo buffering lekunda 4K video ela play avtundhi?",
        "myth": "Prathi video America main server nunchi live travel avtundhi anukuntaru — adhi chala slow avtundhi!",
        "core": "Popular videos ni local city CDN servers lo copy chesi pettukuntaru, plus Redis cache DB queries skip chesthundhi!",
        "step": "Request nearest edge server nunchi 20 milliseconds lo response ichesthundhi — ZERO lag!",
    },
    # DAY 38 — How Apps Work
    {
        "topic_index": 75, "category": "How Apps Work",
        "title": "Load Balancer — Handling 10 Crore Users",
        "nodes": ["10M Users", "Load Balancer", "Server 1 / 2 / 3", "Shared DB"],
        "hook": "IPL final time lo Hotstar meedha 5 crore mandhi okesari chustharu — server crash avvakunda ela handle chestharu?",
        "myth": "Okkate giant supercomputer motham traffic handle chesthundhi anukuntaru — okka crash tho site down avtundhi!",
        "core": "Load Balancer anedhi traffic police laga: vache users ni thousands of small servers ki equal ga distribute chesthundhi!",
        "step": "Oka server down aina Load Balancer ventane healthy server ki traffic shift chesi app ni online lo unchutundhi!",
    },
    {
        "topic_index": 76, "category": "How Apps Work",
        "title": "How WebSockets Power Real-Time Chat (WhatsApp)",
        "nodes": ["Sender App", "Open WS Tunnel", "Chat Server", "Receiver App"],
        "hook": "WhatsApp message send cheyyagane refresh cheyyakunda avthali phone lo instant ga pop avtundhi — ela?",
        "myth": "Phone prathi second 'message vachindha?' ani adagadam valla instant ga vasthundhi anukokandi!",
        "core": "WebSocket oka always-open two-way phone call tunnel create chesthundhi client and server madhya!",
        "step": "Message ravagane server milliseconds lo open tunnel dwara push chesthundhi — instant double tick!",
    },
    # DAY 39 — Everyday Tech
    {
        "topic_index": 77, "category": "Everyday Tech",
        "title": "How UPI Payments Work in 2 Seconds",
        "nodes": ["GPay/PhonePe", "NPCI Switch", "Sender Bank", "Receiver Bank"],
        "hook": "Tea shop lo QR scan chesi PIN kottagane 2 seconds lo money transfer ela jaruguthundho telusa?",
        "myth": "PhonePe leda GPay mee money store chesi send chesthundhi anukuntaru — money eppudu bank lone untundhi!",
        "core": "NPCI UPI switch anedhi central bridge: mee PIN encrypt chesi sender bank & receiver bank ni connect chesthundhi!",
        "step": "Bank balance debit chesi receiver bank credit confirm cheyyagane green tick screen meedha vasthundhi!",
    },
    {
        "topic_index": 78, "category": "Everyday Tech",
        "title": "How QR Codes Work (Even When Damaged!)",
        "nodes": ["3 Corner Squares", "Binary Grid", "Reed-Solomon ECC", "Decoded URL"],
        "hook": "QR code 30 percent chimpi poina kuda phone camera exact ga link ela read chesthundho telusa?",
        "myth": "QR code anedhi random black dots pattern anukuntaru — prathi dot ki strict math meaning undhi!",
        "core": "Moodu corner squares orientation chepthayi, and migatha grid Reed-Solomon error-correction backup data store chesthundhi!",
        "step": "Camera dots ni 0s and 1s ga convert chesi damaged dots ni math formula tho recover chesi URL open chesthundhi!",
    },
    # DAY 40 — Everyday Tech
    {
        "topic_index": 79, "category": "Everyday Tech",
        "title": "How OTP / Authenticator Works Without Internet",
        "nodes": ["Secret Seed", "Current Time (30s)", "HMAC-SHA1 Hash", "6-Digit OTP"],
        "hook": "Flight mode lo unna kuda Google Authenticator app exact 6-digit OTP ela generate chesthundhi?",
        "myth": "App internet dwara server nunchi OTP download chesthundhi anukokandi — offline lo kuda math tho work avtundhi!",
        "core": "Setup appudu phone and server okate secret key share chesukuntayi, tarvata current 30-second clock timestamp tho mix chesthayi!",
        "step": "Renduu side lu same HMAC math formula run chesthe exact same 6-digit code match avtundhi!",
    },
    {
        "topic_index": 80, "category": "Everyday Tech",
        "title": "How Docker Fixes 'It Works On My Machine'",
        "nodes": ["App Code + Deps", "Docker Image", "Linux Container", "Any Cloud Server"],
        "hook": "Mee laptop lo run aina code server lo crash avthundhi — Docker containers aa problem ni ela permanently solve chesthayi?",
        "myth": "Docker anedhi full Virtual Machine laga separate OS install chesthundhi anukokandi — chala lightweight!",
        "core": "Container anedhi shipping box laga: app code, Python version, FFmpeg anni pack chesi host OS kernel share chesthundhi!",
        "step": "Laptop lo, AWS lo, Render lo — ekkada run chesina exact same environment, zero crash!",
    },
]


def get_all_season2_topics() -> List[Season2TopicPackage]:
    """Build Season 2 visual explainer packages with MiniMax-H3 shot tables & prompts."""
    out: List[Season2TopicPackage] = []
    for i, raw in enumerate(_RAW_SEASON2_TOPICS):
        day = 31 + (i // 2)
        slot = 1 if (i % 2 == 0) else 2
        nodes = raw["nodes"]
        beats = [
            DSABeatSpec(
                beat_number=1, beat_type="hook", duration_sec=8.5,
                title_top=raw["category"].upper(),
                title_highlight=raw["title"].upper(),
                pill_badges=["HOW TECH WORKS", "SEASON 2"],
                visual_mode="prefix_array",
                array_values=[1, 2, 3, 4],
                visual_labels=nodes,
                active_indices=[0],
                sfx="chime",
                narration_tenglish=raw["hook"],
            ),
            DSABeatSpec(
                beat_number=2, beat_type="wrong_guess", duration_sec=8.0,
                title_top="COMMON MYTH",
                title_highlight="NOT TRUE!",
                wrong_badges=["Common Myth?"],
                visual_mode="prefix_array",
                array_values=[1, 2, 3, 4],
                visual_labels=nodes,
                sfx="buzzer",
                narration_tenglish=raw["myth"],
            ),
            DSABeatSpec(
                beat_number=3, beat_type="intuition", duration_sec=9.5,
                title_top="HOW IT REALLY WORKS",
                title_highlight=raw["category"].upper(),
                equation_badges=[" → ".join(nodes[:3])],
                visual_mode="prefix_array",
                array_values=[1, 2, 3, 4],
                visual_labels=nodes,
                active_indices=[0, 1, 2],
                sfx="pop",
                narration_tenglish=raw["core"],
            ),
            DSABeatSpec(
                beat_number=4, beat_type="step_build", duration_sec=11.0,
                title_top="STEP-BY-STEP FLOW",
                title_highlight="BEHIND THE SCENES",
                equation_badges=[" → ".join(nodes)],
                visual_mode="prefix_array",
                array_values=[1, 2, 3, 4],
                visual_labels=nodes,
                active_indices=[0, 1, 2, 3],
                sfx="pop",
                narration_tenglish=raw["step"],
            ),
            DSABeatSpec(
                beat_number=5, beat_type="challenge", duration_sec=12.0,
                title_top="FOLLOW FOR DAILY TECH",
                title_highlight="COMPUTERS • APPS • OS",
                pill_badges=["FOLLOW US", "SAVE THIS REEL"],
                visual_mode="prefix_array",
                array_values=[1, 2, 3, 4],
                visual_labels=nodes,
                active_indices=[0, 1, 2, 3],
                sfx="success_ding",
                narration_tenglish=(
                    "Ilanti interesting computer, OS, and app secrets roju Telugu lo telusukovalante maa page ni follow avvandi! "
                    "Next video lo ye tech topic kavalo comment cheyyandi!"
                ),
            ),
        ]
        shots = build_dsa_shot_table(raw["title"], ["TechDecoded", raw["category"]], beats)
        h3 = build_dsa_h3_prompts(raw["title"], raw["topic_index"], ["TechDecoded", raw["category"]], beats)
        caption = (
            f"How Tech Works #{raw['topic_index']} — {raw['title']} ({raw['category']})\n\n"
            f"{raw['hook']}\n\n"
            f"Flow: {' -> '.join(nodes)}\n\n"
            f"Follow @the_python_master for daily simple Telugu tech & coding visual explainers!\n\n"
            f"#ComputerScience #OperatingSystems #HowAppsWork #TechInTelugu #SoftwareEngineering"
        )
        out.append(
            Season2TopicPackage(
                topic_index=raw["topic_index"],
                slot_day=day,
                slot_number=slot,
                category=raw["category"],
                title=raw["title"],
                hook_summary=raw["hook"],
                flow_nodes=nodes,
                instagram_caption=caption,
                beats=beats,
                shot_table=shots,
                h3_prompts=h3,
            )
        )
    return out
