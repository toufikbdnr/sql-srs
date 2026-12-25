SELECT p.name AS pokemon_name, p.type, a.ability_name
FROM pokemon_info p
INNER JOIN pokemon_abilities a ON p.pokemon_id = a.pokemon_id;
