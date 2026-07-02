-- =====================================================================
-- IFRI_MentorLink - Schema pour PostgreSQL (compatible MySQL avec
-- adaptations mineures : AUTO_INCREMENT au lieu de SERIAL, TEXT au lieu
-- de certains types).
-- =====================================================================

CREATE TABLE IF NOT EXISTS mentors (
    id              SERIAL PRIMARY KEY,
    nom             VARCHAR(120) NOT NULL,
    matieres        TEXT NOT NULL,        -- liste JSON, ex: ["Python","SQL"]
    disponibilites  TEXT NOT NULL,        -- liste JSON de creneaux
    filiere         VARCHAR(120) NOT NULL,
    format_mentorat VARCHAR(30)  NOT NULL -- 'Presentiel' | 'En ligne' | 'Les deux'
);

-- Donnees de demonstration (au moins 3 mentors exiges par le sujet)
INSERT INTO mentors (nom, matieres, disponibilites, filiere, format_mentorat) VALUES
('Aicha DOSSOU',
 '["Algorithmique","Python","Bases de donnees"]',
 '[{"jour":"Lundi","debut":"14:00","fin":"16:00"},{"jour":"Mercredi","debut":"10:00","fin":"12:00"}]',
 'Genie Logiciel', 'En ligne'),

('Kevin AGOSSOU',
 '["Reseaux","Systeme d''exploitation","Securite"]',
 '[{"jour":"Mardi","debut":"09:00","fin":"11:00"},{"jour":"Jeudi","debut":"15:00","fin":"17:00"}]',
 'Systeme et Reseaux & IoT', 'Presentiel'),

('Belinda HOUNSOU',
 '["Intelligence Artificielle","Python","Statistiques"]',
 '[{"jour":"Lundi","debut":"16:00","fin":"18:00"},{"jour":"Vendredi","debut":"09:00","fin":"11:00"}]',
 'Intelligence Artificielle', 'Les deux'),

('Fabrice ZINSOU',
 '["Bases de donnees","SQL","Modelisation"]',
 '[{"jour":"Mercredi","debut":"13:00","fin":"15:00"},{"jour":"Samedi","debut":"10:00","fin":"12:00"}]',
 'Systeme d''Information', 'En ligne'),

('Nadège AHOUANSOU',
 '["Algorithmique","Structures de donnees","Java"]',
 '[{"jour":"Jeudi","debut":"08:00","fin":"10:00"},{"jour":"Vendredi","debut":"14:00","fin":"16:00"}]',
 'Genie Logiciel', 'Presentiel');
