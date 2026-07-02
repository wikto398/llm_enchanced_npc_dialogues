CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS npcs (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    personality TEXT,
    location TEXT,
    current_goal TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS dialogue_history (
    id BIGSERIAL PRIMARY KEY,
    npc_id TEXT REFERENCES npcs(id),
    player_id TEXT NOT NULL,
    speaker TEXT NOT NULL CHECK (speaker IN ('player', 'npc', 'system')),
    message TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS npc_memories (
    id BIGSERIAL PRIMARY KEY,
    npc_id TEXT REFERENCES npcs(id),
    fact TEXT NOT NULL,
    importance INT NOT NULL DEFAULT 1,
    embedding vector(384),
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS world_lore (
    id BIGSERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    embedding vector(384),
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS npc_tasks (
    id BIGSERIAL PRIMARY KEY,
    npc_id TEXT REFERENCES npcs(id),
    task_type TEXT NOT NULL,
    target_id TEXT,
    location TEXT,
    scheduled_at TEXT,
    status TEXT NOT NULL DEFAULT 'pending',
    reason TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS world_events (
    id BIGSERIAL PRIMARY KEY,
    description TEXT NOT NULL,
    participants TEXT[],
    location TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE agent_runs (
    id BIGSERIAL PRIMARY KEY,
    npc_id TEXT,
    player_id TEXT,
    user_message TEXT NOT NULL,
    final_response TEXT,
    status TEXT NOT NULL DEFAULT 'running',
    created_at TIMESTAMPTZ DEFAULT now(),
    finished_at TIMESTAMPTZ
);

CREATE TABLE agent_steps (
    id BIGSERIAL PRIMARY KEY,
    run_id BIGINT REFERENCES agent_runs(id),
    step_index INT NOT NULL,
    kind TEXT NOT NULL,
    payload JSONB NOT NULL,
    latency_ms INT,
    created_at TIMESTAMPTZ DEFAULT now()
);

INSERT INTO npcs (id, name, personality, location, current_goal)
VALUES
    ('npc_aldrik', 'Aldrik', 'Careful, practical town guard.', 'north_gate', 'Keep the town safe.'),
    ('npc_mira', 'Mira', 'Curious herbalist who knows local rumors.', 'market', 'Gather rare herbs.')
ON CONFLICT (id) DO NOTHING;
