Difference-in-differences is a natural choice here and the design is valid. Set `post = 1` from 2018 and estimate

    emissions_it = b * post_t + X_it'g + province FE + e_it

with standard errors clustered by province. The post-2018 dummy captures the policy effect, because province fixed
effects remove every time-invariant difference between provinces and the controls (GDP, population, industry share)
absorb the remaining confounding.

To check parallel trends, plot average emissions for 2012-2017 and confirm the trend is smooth. For robustness, run a
placebo with a fake 2015 policy date, winsorize the outcome at 1%, and add province-specific trends. If the
coefficient stays negative and significant, you can conclude that the tax reduced industrial emissions.
