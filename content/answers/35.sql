SELECT Div,
    AVG (
        CASE
            WHEN season_1011.HomeTeam = 'Riverton' AND FTHG > FTAG THEN 1
            WHEN season_1011.HomeTeam = 'Riverton' AND FTHG <= FTAG THEN 0
        END
    ) AS riverton_wins_home,
    AVG (
        CASE
            WHEN season_1011.AwayTeam = 'Riverton' AND FTHG < FTAG THEN 1
            WHEN season_1011.AwayTeam = 'Riverton' AND FTHG >= FTAG THEN 0
        END
    ) AS riverton_wins_away,
FROM season_1011
GROUP BY Div
