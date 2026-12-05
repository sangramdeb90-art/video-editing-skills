"""Ready-made numeric recipes (the runner sorts skills into pipeline order automatically)."""

RECIPES = {
    'Hinglish Fitness Myth-Busting Reel': ['004', '006', '010', '015', '091', '094', '105', '107', '108', '124', '125', '139', '150'],
    'High-Retention Instagram Reel': ['004', '006', '010', '015', '091', '094', '105', '107', '108', '122', '139', '150'],
    'My Hinglish Fitness Reel (clean, voice untouched)': ['004', '006', '010', '091', '105', '108', '139', '030'],
    'Car Review & Telemetry Reel': ['004', '006', '010', '021', '022', '027', '099', '115', '128', '139', '140', '015', '030'],
    'Transformation / Photo Comparison Reel': ['123', '049', '113', '114', '101', '139', '015', '030'],
    'YouTube Fitness / Car Deep-Dive (16:9)': ['003', '004', '006', '015', '021', '031', '032', '046', '051', '063', '070', '080', '084'],
    'Long-Form Science-Backed YouTube': ['004', '005', '006', '009', '016', '031', '032', '063', '065', '069', '070', '071', '079', '084', '015', '029'],
    'Long-Form Travel & Automotive Vlog': ['002', '008', '026', '022', '025', '028', '047', '052', '055', '086', '054', '017', '015', '029'],
    'Podcast / Interview (2 people)': ['003', '009', '012', '004', '034', '082', '061', '015', '029'],
    'Reel -> Instagram Carousel': ['152', '169', '161'],
    'Tips Carousel from a Script': ['151', '169', '161'],
    'Photo Post (enhance, grade, crop, export)': ['162', '163', '165', '166', '172'],
    'YouTube Thumbnail from a Frame': ['162', '163', '168'],
    'Format 1 · Mono Gold Depth (B&W + 3D text behind you)': ['004', '006', '010', '147', '173', '174', '091', '105', '139', '030'],
    'Long Video -> Shorts': ['004', '006', '010', '027', '099', '107', '105', '015', '030'],
}

GROUPS = {
    'Ingestion, sync & cleanup': (1, 8), 'Transcription & language': (9, 13), 'Audio mastering & sound design': (14, 20),
    'Colour grading & mastering': (21, 26), 'Smart framing & export': (27, 30),
    'A-roll pacing & camera movement': (31, 45), 'B-roll visuals & overlays': (46, 60), 'C-roll graphics, data & citations': (61, 78),
    'Long-form captions, titles & typography': (79, 90),
    '3D & background-styled captions': (91, 106), '9:16 hooks & A-roll mechanics': (107, 120),
    'C-roll motion graphics & collages': (121, 138), 'Reel polish, SFX & fonts': (139, 150),
    'Instagram carousels': (151, 161), 'Photo & image editing': (162, 172), 'Reel template looks (B&W, text behind presenter, explainer)': (173, 175),
}
