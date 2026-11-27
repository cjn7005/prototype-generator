CREATE TABLE greetings (
    id SERIAL PRIMARY KEY,
    greeting VARCHAR(256) NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    id SERIAL PRIMARY KEY,
    session_id UUID NOT NULL
);
