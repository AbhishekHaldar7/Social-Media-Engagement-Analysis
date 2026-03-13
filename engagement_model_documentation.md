# Advanced Engagement Simulator: Mathematical Model & Logic

This document explains the conceptual model, mathematical logic, and philosophical approach used to simulate realistic social media engagement metrics (Views, Likes, Retweets, Replies, and Quotes) for our synthetic data.

## The Problem with Basic "Linear" Simulation

Early attempts at simulating engagement often rely on simple linear scaling: taking a user's follower count and multiplying it by random percentages to calculate views and interactions. This approach produces data that look obviously synthetic because real social networks distribute attention through **power-law distributions**, not linear ones.

In reality:
- **90% of posts get minimal engagement** (forming the "long tail" of the internet).
- **A tiny fraction (1% or less) go massively viral**, receiving thousands of times more engagement than the average.
- **Low-follower accounts can still go viral** if their content triggers algorithmic sharing.
- **Timing matters immensely**, with engagement opportunities decaying rapidly within the first 24 hours.

## Our Four-Layer Simulation Model

To generate statistically realistic data that mirrors true platform behavior (like X/Twitter), our logic applies four consecutive mathematical layers:

### Layer 1: Pareto Projections (The Long-Tail Effect)
Instead of uniform random distribution, baseline views are subjected to a Pareto (power-law) distribution.
- **Implementation:** Using `numpy.random.pareto` with a shape parameter ($\alpha$) around 1.8. 
- **Effect:** The vast majority of random draws yield very small multipliers (the 90% who flop), while extremely rare draws yield massive, outlier multipliers (the viral hits). 

### Layer 2: Probabilistic Virality States
Real algorithms don't just "share more" linearly. Content is bucketed into algorithmic tiers. We simulate this by classifying every post into one of three probabilistic states before assigning views:

*   **Normal (98% chance):** Receives standard baseline views (sublinear scaling based on $\sqrt{\text{followers}}$, to prevent massive accounts from totally breaking the math).
*   **Viral (1.98% chance):** Receives a massive multiplier (e.g., 5x to 50x boost).
*   **Mega-Viral (0.01% chance):** Receives an astronomical multiplier (e.g., 500x to 5000x boost).

**The Underdog Effect:** To mimic reality, accounts with fewer followers actually have a *slightly higher* probability of entering the "Viral" tier, simulating how the algorithm rewards outperforming content relative to its origin size.

### Layer 3: Algorithmic Boosts & Temporal Variables
Real algorithms use weighted signals. We apply these as independent scaling multipliers:
*   **Verified Status Boost:** $\times ~1.4$ (Platforms prioritize paid/verified creators).
*   **Media Boost:** $\times ~1.25$ (Images/Videos retain attention longer, pushing them further in the feed).
*   **Time-of-Day/Day-of-Week:** Content posted during peak active hours (lunchtime, evenings) receives algorithmic amplification ($\times ~1.45$), while midnight posting is penalized ($\times ~0.6$).
*   **Age Decay:** Engagement decays exponentially. A post is considered "dead" to the algorithm after ~72 hours.

### Layer 4: Flexible Conversion Funnels
Once final `Views` are calculated via layers 1-3, interactions act as a conversion funnel. Crucially, in our model, **conversion rates improve when a post is viral**.

*   **Normal Posts:** Likes convert at 0.8% - 4% of views.
*   **Viral Posts:** Likes convert at 1.5% - 8% of views (people are more likely to like something that already has momentum—social proof).
*   **Mega-Viral Posts:** Likes convert at 5% - 20%.

Further down the funnel, Retweets are a fraction of Likes, Replies are a fraction of Retweets, and Quote tweets are the smallest fraction. The code mathematically enforces this hierarchy (`Views > Likes > Retweets > Quotes`) so no post accidentally generates more retweets than actual views.

---

## Configuration & Customization
This model is highly configurable. By tweaking the $\alpha$ of the Pareto distribution and the probabilities of the Viral states, the same base logic can simulate different social networks:

- **LinkedIn Mode:** Lower viral probability ($0.5\%$), larger Pareto shape ($2.2$ - less extreme variations), heavier emphasis on verified/professional tags.
- **TikTok Mode:** Higher viral probability ($10\%$), smaller Pareto shape ($1.2$ - extremely volatile and viral), very little reliance on follower count, entirely content-driven.
- **X/Twitter Mode:** The balanced default used in our simulation (`analyzed_advanced.py`), resting heavily on both follower baseline and algorithmic amplification of media/verification.
