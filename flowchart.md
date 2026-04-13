## Music Recommender — Data Flow

```mermaid
flowchart TD
    A[(songs.csv\n20 songs)] --> B[Load all songs\ninto Song objects]
    C([User Preferences\ngenre · mood · energy\nacousticness · speechiness\ninstrumentalness]) --> D[Build UserProfile]

    B --> E
    D --> E

    E([Pick next song\nfrom catalog])

    E --> F{Genre\nmatch?}
    F -->|Yes| F1[+2.0 pts]
    F -->|No|  F2[+0.0 pts]

    F1 --> G
    F2 --> G

    G{Mood\nmatch?}
    G -->|Yes| G1[+1.5 pts]
    G -->|No|  G2[+0.0 pts]

    G1 --> H
    G2 --> H

    H[Energy proximity\n1.0 - distance  × 1.5]
    H --> I[Acousticness proximity\n1.0 - distance  × 1.0]
    I --> J[Speechiness proximity\n1.0 - distance  × 0.5]
    J --> K[Instrumentalness proximity\n1.0 - distance  × 0.5]

    K --> L[Sum all points\nMax possible = 7.0]
    L --> M[(song · score\npair saved)]

    M --> N{More songs\nin catalog?}
    N -->|Yes — loop back| E
    N -->|No| O[Sort all pairs\nby score descending]

    O --> P[Slice top K results]
    P --> Q([Ranked recommendations\n+ plain-language explanation\nfor each song])
```
