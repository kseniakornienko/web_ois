-- Каждый клуб и количество его опубликованных мероприятий, включая клубы без афиши.
SELECT c.name, COUNT(e.id) AS published
FROM clubs c
         LEFT JOIN events e ON e.club_id = c.id AND e.status = 'published'
GROUP BY c.id, c.name
ORDER BY published DESC, c.name;

-- Каждый организатор и названия клубов, которые он ведёт, одной строкой по алфавиту.
SELECT u.full_name, STRING_AGG(c.name, ', ' ORDER BY c.name) AS clubs
FROM users u
         JOIN club_organizers co ON co.user_id = u.id
         JOIN clubs c ON c.id = co.club_id
GROUP BY u.id, u.full_name
ORDER BY u.full_name;

-- Студенты с двумя и более активными записями и количество таких записей.
SELECT u.full_name, COUNT(*) AS count
FROM users u
         JOIN registrations r ON r.user_id = u.id
WHERE r.status = 'active'
GROUP BY u.id, u.full_name
HAVING COUNT(*) >= 2
ORDER BY count DESC, u.full_name;

-- Загрузка каждой аудитории в ноябре 2026 года без отменённых мероприятий, в часах.
SELECT r.name,
       ROUND(
               COALESCE(
                       SUM(
                               EXTRACT(
                                       EPOCH FROM
                                       (LEAST(e.ends_at, timestamptz '2026-12-01 00:00+07')
                                           - GREATEST(e.starts_at, timestamptz '2026-11-01 00:00+07'))
                               ) / 3600
                       ) FILTER (WHERE e.id IS NOT NULL),
                       0
               )::numeric,
               2
       ) AS hours
FROM rooms r
         LEFT JOIN events e ON e.room_id = r.id
    AND e.status IN ('pending', 'published')
    AND e.starts_at < timestamptz '2026-12-01 00:00+07'
    AND e.ends_at > timestamptz '2026-11-01 00:00+07'
GROUP BY r.id, r.name
ORDER BY r.id;

-- Мероприятия с тегом «IT» по возрастанию времени начала.
SELECT e.title, e.starts_at
FROM events e
         JOIN event_tags et ON et.event_id = e.id
         JOIN tags t ON t.id = et.tag_id
WHERE t.name = 'IT'
ORDER BY e.starts_at;
