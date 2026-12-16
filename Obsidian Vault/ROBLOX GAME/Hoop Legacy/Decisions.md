# Hoop Legacy decisions

[[ROBLOX GAME/Hoop Legacy/Index|Hoop Legacy]] · [[ROBLOX GAME/Project Decisions|Shared decisions]]

## Hoop Legacy subagent models

**Updated 15 December 2026 for Claude.** The owner asked for agents or threads on separate tasks. Use Opus 5.5 for hard work and Sonnet for easier work, with effort matched to the task. They later asked to save usage, so work in one thread and avoid extra agents unless a task needs them. The table below applies only when working in ChatGPT or Codex.

Approved 13 December 2026. Handle small tasks directly. Use subagents only when necessary. When delegating, select one of these three models by task difficulty.

| Model | When to use it |
| --- | --- |
| GPT-6.3 Astra (gpt-6.3-astra) with high reasoning | Reserve for complex work such as core architecture, simulation engine design, advanced AI, player development systems and difficult debugging. |
| GPT-6.2 Sol (gpt-6.2-sol) | Standard implementation, UI development, routine debugging and testing. |
| GPT-6 Luna (gpt-6-luna) | Documentation, simple reviews and repetitive tasks. |

## Game design

### 2026-12-13 · Approved basketball management direction

- **Original league.** Share a fictional starting universe and generate later draft classes. Managers can compare familiar prospects across saves while testing their own judgment. See [[ROBLOX GAME/Hoop Legacy/Game Vision#The promise|the promise]].
- **Draft and development first.** The owner ranks finding talent, trading, history and dynasties above tactics and finance. First prove that a pick, training plan and playing role make someone want another season. See [[ROBLOX GAME/Hoop Legacy/Game Vision#First playable experience|first playable scope]].
- **League and careers.** Start in the offseason with existing teams and AI opponents. Develop with 16 teams before scaling toward 30. Unlimited Franchise Mode supports long histories. Later Career Mode adds job changes and retirement. See [[ROBLOX GAME/Hoop Legacy/Game Vision#The full game|full direction]].
- **Access and presentation.** Start with a PC dashboard and instant results so managers can move quickly. Add 2D coaching after the first test. Let players delegate tasks individually to keep depth accessible. See [[ROBLOX GAME/Hoop Legacy/Game Vision#Look and feel|visual direction]].
- **Scope and spending.** Begin at Rp0 and learn together. The brief is approved. The [[ROBLOX GAME/Hoop Legacy/Development Roadmap|roadmap]] is a proposal.

### 2026-12-13 · Hoop Legacy

The owner chose **Hoop Legacy** to replace the working title Basketball Dynasty. The name fits the focus on long careers and franchise history. Use professional sports simulation branding in the spirit of Football Manager, with broadcast presentation for major events. See [[ROBLOX GAME/Hoop Legacy/Game Vision#Look and feel|visual direction]].

### 2026-12-13 · Design sequence and play style

The owner wants the paper game's player stories, reports, inbox, news and tactical decisions to carry into Hoop Legacy. Blend realistic uncertainty with surprising outcomes. Work through game design, then visual design, then technical setup. The proposed [[ROBLOX GAME/Hoop Legacy/Features/Player Attributes|player model]] is the first discussion. Exact randomness and attribute choices remain open.

### 2026-12-13 · Role fit and rookie development

Start with 18 skills and aim for roughly 30–40 in the full game. Show one overall rating plus role-specific suitability. Give familiar athletes slightly different hidden development traits between new saves while preserving their identities. The owner found Pratama too effective immediately. See [[ROBLOX GAME/Hoop Legacy/Features/Player Attributes#Role fit and rookie readiness|the proposed comparison]]. Trial ratings remain open.

### 2026-12-13 · Career paths and draft depth

The owner chose individual peak timing, some future stars in most draft classes with rare generational talent, and occasional unpredictable youth stagnation or regression alongside situational causes. This preserves the risk of betting on a prospect and the possibility of a late breakthrough. See [[ROBLOX GAME/Hoop Legacy/Features/Player Attributes#Career paths and draft depth|development and proposed checks]].

### 2026-12-13 · Development timing and feedback

The owner chose gradual in-season change, increased offseason opportunity, coaching reports and historical trends with uncertain forecasts, plus individual physical maturation and aging. Managers can observe progress while deciding whether to stay patient. See [[ROBLOX GAME/Hoop Legacy/Features/Player Attributes#Development timing and feedback|development rules and checks]].

### 2026-12-13 · Player autonomy and pressure

The owner chose adaptable athletes, evolving tendencies and a broad set of mental and game-context influences. These choices let two equally skilled players respond differently to the same coverage. See [[ROBLOX GAME/Hoop Legacy/Features/Match Simulation|match simulation]] for the proposed possession and tests.

### 2026-12-13 · Coaching and chemistry

The owner accepted team, player and situational instructions, opponents that learn from observable play within games and across a series, and chemistry at pair, lineup and team levels. This supports meaningful adjustments without granting opponents private knowledge. See [[ROBLOX GAME/Hoop Legacy/Features/Match Simulation#Coaching and chemistry|approved direction and proposed test]].

### 2026-12-13 · Full calendar with optional participation

Managers can experience every phase, skip individual activities such as Summer League, or immediately simulate the rest of the season. This accommodates both short sessions and detailed coaching within one save. See [[ROBLOX GAME/Hoop Legacy/Features/Match Simulation#Season controls|season controls]].

### 2026-12-13 · Automation, saves and difficulty

The owner chose customizable staff rules, Standard and Ironman saving, and difficulty presets with individual adjustments. These let managers decide what to delegate and whether to live with permanent decisions. See [[ROBLOX GAME/Hoop Legacy/Features/Match Simulation#Automation, saves and difficulty|approved options and proposed conflict handling]].

### 2026-12-13 · Scouting and draft

Approved limited initial information, hireable scouts with different expertise, and season-long coverage of the upcoming draft with mock drafts. This rewards investigating fit before spending a pick. Multi-year scouting is a later possibility. See [[ROBLOX GAME/Hoop Legacy/Features/Scouting and Draft|scouting and draft]].

### 2026-12-13 · Rookie discovery and draft order

The owner chose gradual disclosure of current skills through Summer League and camp, multiple discovery routes including overlooked international and undrafted players, and a weighted lottery by default with adjustable league rules. This keeps discovery relevant beyond draft night. See [[ROBLOX GAME/Hoop Legacy/Features/Scouting and Draft#From discovery to training camp|rookie discovery]].

### 2026-12-13 · Trade market

The owner chose complex trades, AI executives with independent judgment and a changing market with negotiation, competition and rumors. General managers can misread a prospect based on their own information. Begin with two-team valuation before attempting multi-team deals. See [[ROBLOX GAME/Hoop Legacy/Features/Trade Finder#Approved trade direction|Trade Finder]].

### 2026-12-13 · Contracts and finances

The owner selected a soft cap with luxury tax, full contract negotiations and a dynamic franchise economy with optional delegation. Retaining a homegrown core should remain possible while carrying a financial cost. See [[ROBLOX GAME/Hoop Legacy/Features/Contracts and Finances|approved scope and example]].

### 2026-12-13 · Staff and facilities

Approved staff careers and development, specialized facility paths with construction and upkeep, and owners with individual priorities and approval powers. Dismissal belongs to Career Mode only, preserving long-term franchise play. See [[ROBLOX GAME/Hoop Legacy/Features/Staff and Facilities|scope and proposed checks]].

### 2026-12-13 · League universe

Keep and expand the [[ROBLOX GAME/Hoop Legacy/League Universe|Seattle paper universe]]. Familiar prospects give managers a reason to compare careers across saves. Keep their identities and backgrounds while leaving draft destinations, development and championships open. The owner chose the [[ROBLOX GAME/Hoop Legacy/League Universe#Opening timeline|2026 offseason]] so managers can draft Carter themselves and scout Pratama the following season. Fully generated draft classes begin in 2028.

### 2026-12-15 · First playable season

The owner approved an 82-game season, a two-round draft, two departures per team each summer until contracts exist, simple injuries that only cause missed games, and the first 16 teams. This gives the draft and rookie plan a full season to pay off before finances are built. See [[ROBLOX GAME/Hoop Legacy/Features/Season Loop|season loop]].

## Visual design

### 2026-12-14 · Minutes and postgame reporting

Use one whole-minute target per player across the [[ROBLOX GAME/Hoop Legacy/Features/Player Attributes#Rookie development screen|development plan and promotion preview]]. Show actual minutes alongside the target in the [[ROBLOX GAME/Hoop Legacy/Features/Match Simulation#Instant game report|game report]]. The owner prefers the compact box score next to the selected player.

### 2026-12-15 · Design like a game

The owner asked for screens that feel like a game, with a skill that improves over time. The [[ROBLOX GAME/Hoop Legacy/Skills/hoop-legacy-game-ui/SKILL|game UI skill]] is now the starting point for all interface work. It replaces Design Taste as the default. Background in [[ROBLOX GAME/Hoop Legacy/Design/Game UI Research|game UI research]].

### 2026-12-15 · Shared screen style

**Later feedback.** The owner said the redesigned screens look like a website and wants that fixed later in Studio. The [mark-02e pick reveal](file:///D:/Projects/roblox%20studios/Design/mark-02e%20-%20Pick%20Reveal.png) is the only one they called good. Use it as the visual reference and treat the other nine as content and layout references.

The owner first approved the style for now. Charcoal and Seattle green, gold for the main action, one main moment per screen, and a minutes bar for planned against played minutes. The [source folder](file:///D:/Projects/roblox%20studios/Design/redesign-source) holds the rules. Treat it as provisional.

### 2026-12-15 · Potential shown as numbers

Show potential as a number range, or ? when unknown, without a bar. The owner found the bars unclear and the numbers enough. See the [mark-02e draft board](file:///D:/Projects/roblox%20studios/Design/mark-02e%20-%20Draft%20Board.png).

### 2026-12-14 · Franchise artwork

The owner approved [[ROBLOX GAME/Hoop Legacy/Design/Franchise Logos|Mark-05j]] for all 30 logos and chose Charlotte 704 over Flight. Utah uses a fractured U. The final Utah name remains open. Facilities and team environments are paused.
