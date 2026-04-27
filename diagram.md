```mermaid
flowchart TD

    subgraph INPUT["1. User Input - Streamlit Web App"]
        U([User enters song title + artist\nup to 5 songs])
    end

    subgraph SPOTIFY["2. Spotify + Claude Feature Estimation - src/spotify.py"]
        SP[Spotify Web API\nverifies song exists\nreturns track metadata]
        CE[Claude claude-haiku-4-5\nestimates energy - acousticness\nspeechiness - instrumentalness\ngenre - mood per song]
        AVG[build_profile_from_tracks\naverages features across\nall input songs into one profile]
    end

    subgraph KB["3. Knowledge Base"]
        DB[(songs.csv\n20-song catalog)]
        MERGE[Merge at runtime\nuser-added songs added\nto catalog pool]
    end

    subgraph AGENT["4. Agentic Loop - src/agent.py"]
        R1[Round 1\nscore_song_weighted\ndefault weights]
        ASSESS[Claude Self-Assessment\ncompares input song features\nvs Round 1 recommendations\nsuggests adjusted weights]
        R2[Round 2\nre-score with\nadjusted weights]
    end

    subgraph GEN["5. AI Generator - src/rag.py - RAG"]
        P[RAG Prompt Builder\nuser profile + top-K Round 2 songs]
        C[Claude claude-haiku-4-5\npersonalized explanation\nfor each recommended song]
        REL[Claude claude-haiku-4-5\nrelated songs outside catalog\nsimilar to top match]
    end

    subgraph OUTPUT["6. Output - Streamlit Web App"]
        O([Ranked results with confidence badges\nrank movement arrows\nAI explanation + related songs])
    end

    subgraph TESTING["7. Reliability and Human Oversight"]
        T1[Unit Tests\ntests/test_recommender.py\n9 tests - scoring - ranking - edge cases]
        T2[Adversarial Profiles\n5 stress-test inputs\nghost genre - impossible combos]
        T3[Catalog Warnings\ndetects ghost genre and missing mood\nbefore recommending]
        H([Human Review\nmodel_card.md - bias and limits\nreflection.md - lessons learned])
    end

    U   --> SP
    SP  --> CE
    CE  --> AVG
    AVG --> MERGE
    DB  --> MERGE
    MERGE --> R1
    AVG -->|profile| R1
    R1  -->|top-K + input features| ASSESS
    ASSESS -->|adjusted weights| R2
    MERGE --> R2
    AVG -->|profile| R2
    R2  -->|top-K songs + scores| P
    AVG -->|user profile context| P
    P   --> C
    C   --> O
    R2  -->|top match| REL
    REL --> O

    R1  -. unit tested .->        T1
    R2  -. adversarial tested .-> T2
    AVG -. guarded by .->         T3
    O   -. reviewed by .->        H
```
