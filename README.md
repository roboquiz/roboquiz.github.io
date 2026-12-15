# RoboQuiz 1.0 project page

Static build of the RoboQuiz 1.0 project page, **Towards General Physical Agents**, served by GitHub Pages.

The overview explains what each track measures and how shared simulation tasks test visual, semantic, and behavioral shifts and failure recovery. Scene and rollout counts are documented with the evaluation data and results.

Built from roboexam/roboexam.github.io, branch `archive/public-paper-sync` at d9ffbcf, with the RoboQuiz logo and title, the institution logos and the technical-support credit added. Data and clips come from the release snapshot `static-snapshot-0f093a7-eval120`.

This snapshot includes the full-width homepage animation, the responsive benchmark map, the four release track names, and [BibTeX for the technical report and companion papers](CITATION.bib). Carry these changes forward when rebuilding from the source branch.

The T3 standings include **Pelican-Unify-2.0-Nano-Preview**. To carry its overall, per-setting,
and per-task data forward after rebuilding the static snapshot, run
`python tools/install_t3_result.py tools/data/pelican_unify_t3.json`.
The cross-track analysis uses the seven-policy cohort.

The leaderboard graphic and its preview cards default to the same Overall metric
as the track tables. Run `python tools/install_overall_leaderboard.py` to carry
this behavior forward when rebuilding this static snapshot.

Run `python tools/install_homepage_epigraph.py` after rebuilding to carry forward
the homepage quotation styling.
Run `python tools/restore_t1_tour_title.py` if the rebuilt homepage is missing
the T1 tour title.

The [technical report PDF](https://roboquiz.github.io/RoboQuiz-1.0.pdf) is served
directly by this site. Keep `RoboQuiz-1.0.pdf` at the site root and run
`python tools/install_report_link.py` after rebuilding to restore the homepage links.
