PRAGMA foreign_keys = ON;

CREATE TABLE Artists (
    artistID   INT PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    country    VARCHAR(50),
    debutYear  INT
);
CREATE TABLE Albums (
    albumID      INT PRIMARY KEY,
    title        VARCHAR(100) NOT NULL,
    releaseDate  DATE,
    artistID     INT NOT NULL,
    FOREIGN KEY (artistID) REFERENCES Artists(artistID)
);
CREATE TABLE Songs (
    songID       INT PRIMARY KEY,
    title        VARCHAR(100) NOT NULL,
    duration     INT,
    genre        VARCHAR(50),
    albumID      INT NOT NULL,
    releaseDate  DATE,
    FOREIGN KEY (albumID) REFERENCES Albums(albumID)
);
CREATE TABLE ArtistContributions (
    songID    INT,
    artistID  INT,
    PRIMARY KEY (songID, artistID),
    FOREIGN KEY (songID)   REFERENCES Songs(songID),
    FOREIGN KEY (artistID) REFERENCES Artists(artistID)
);

-- Artists
INSERT INTO Artists VALUES (1, 'Kendrick Lamar', 'USA', 2011);
INSERT INTO Artists VALUES (2, 'Jay-Z', 'USA', 1996);
INSERT INTO Artists VALUES (3, 'Rihanna', 'Barbados', 2005);
INSERT INTO Artists VALUES (4, 'Marvin Gaye', 'USA', 1961);
INSERT INTO Artists VALUES (5, 'The Beatles', 'UK', 1963);
INSERT INTO Artists VALUES (6, 'Fleetwood Mac', 'UK', 1968);
INSERT INTO Artists VALUES (7, 'Adele', 'UK', 2008);
INSERT INTO Artists VALUES (8, 'Dua Lipa', 'UK', 2017);
INSERT INTO Artists VALUES (9, 'Daft Punk', 'France', 1997);
INSERT INTO Artists VALUES (10, 'Norah Jones', 'USA', 2002);
INSERT INTO Artists VALUES (11, 'Drake', 'Canada', 2010);

-- Albums
INSERT INTO Albums VALUES (1, 'good kid, m.A.A.d city', '2012-10-22', 1);
INSERT INTO Albums VALUES (2, 'The Blueprint', '2001-09-11', 2);
INSERT INTO Albums VALUES (3, 'Anti', '2016-01-28', 3);
INSERT INTO Albums VALUES (4, 'What''s Going On', '1971-05-21', 4);
INSERT INTO Albums VALUES (5, 'Abbey Road', '1969-09-26', 5);
INSERT INTO Albums VALUES (6, 'Rumours', '1977-02-04', 6);
INSERT INTO Albums VALUES (7, '21', '2011-01-24', 7);
INSERT INTO Albums VALUES (8, 'Future Nostalgia', '2020-03-27', 8);
INSERT INTO Albums VALUES (9, 'Discovery', '2001-03-12', 9);
INSERT INTO Albums VALUES (10, 'Homework', '1997-01-20', 9);
INSERT INTO Albums VALUES (11, 'Come Away with Me', '2002-02-26', 10);
INSERT INTO Albums VALUES (12, 'Feels Like Home', '2004-02-09', 10);

-- Songs
INSERT INTO Songs VALUES (1, 'Swimming Pools (Drank)', 313, 'Hip-Hop', 1, '2012-10-22');
INSERT INTO Songs VALUES (2, 'Poetic Justice', 300, 'Hip-Hop', 1, '2012-10-22');
INSERT INTO Songs VALUES (3, 'Izzo (H.O.V.A.)', 240, 'Hip-Hop', 2, '2001-09-11');
INSERT INTO Songs VALUES (4, 'Takeover', 313, 'Hip-Hop', 2, '2001-09-11');
INSERT INTO Songs VALUES (5, 'Work', 219, 'R&B', 3, '2016-01-28');
INSERT INTO Songs VALUES (6, 'Needed Me', 191, 'R&B', 3, '2016-01-28');
INSERT INTO Songs VALUES (7, 'What''s Going On', 233, 'R&B', 4, '1971-05-21');
INSERT INTO Songs VALUES (8, 'Mercy Mercy Me (The Ecology)', 196, 'R&B', 4, '1971-05-21');
INSERT INTO Songs VALUES (9, 'Come Together', 260, 'Rock', 5, '1969-09-26');
INSERT INTO Songs VALUES (10, 'Here Comes the Sun', 185, 'Rock', 5, '1969-09-26');
INSERT INTO Songs VALUES (11, 'Go Your Own Way', 218, 'Rock', 6, '1977-02-04');
INSERT INTO Songs VALUES (12, 'Dreams', 257, 'Rock', 6, '1977-02-04');
INSERT INTO Songs VALUES (13, 'Rolling in the Deep', 228, 'Pop', 7, '2011-01-24');
INSERT INTO Songs VALUES (14, 'Someone Like You', 285, 'Pop', 7, '2011-01-24');
INSERT INTO Songs VALUES (15, 'Don''t Start Now', 183, 'Pop', 8, '2020-03-27');
INSERT INTO Songs VALUES (16, 'Levitating', 203, 'Pop', 8, '2020-03-27');
INSERT INTO Songs VALUES (17, 'One More Time', 320, 'Electronic', 9, '2001-03-12');
INSERT INTO Songs VALUES (18, 'Digital Love', 298, 'Electronic', 9, '2001-03-12');
INSERT INTO Songs VALUES (19, 'Around the World', 429, 'Electronic', 10, '1997-01-20');
INSERT INTO Songs VALUES (20, 'Da Funk', 328, 'Electronic', 10, '1997-01-20');
INSERT INTO Songs VALUES (21, 'Don''t Know Why', 186, 'Jazz', 11, '2002-02-26');
INSERT INTO Songs VALUES (22, 'Come Away with Me', 198, 'Jazz', 11, '2002-02-26');
INSERT INTO Songs VALUES (23, 'Cold, Cold Heart', 218, 'Jazz', 11, '2002-02-26');
INSERT INTO Songs VALUES (24, 'Sunrise', 200, 'Jazz', 12, '2004-02-09');

-- ArtistContributions (main artist of each song, plus featured artists)
INSERT INTO ArtistContributions VALUES (1, 1);
INSERT INTO ArtistContributions VALUES (2, 1);
INSERT INTO ArtistContributions VALUES (2, 11);
INSERT INTO ArtistContributions VALUES (3, 2);
INSERT INTO ArtistContributions VALUES (4, 2);
INSERT INTO ArtistContributions VALUES (5, 3);
INSERT INTO ArtistContributions VALUES (5, 11);
INSERT INTO ArtistContributions VALUES (6, 3);
INSERT INTO ArtistContributions VALUES (7, 4);
INSERT INTO ArtistContributions VALUES (8, 4);
INSERT INTO ArtistContributions VALUES (9, 5);
INSERT INTO ArtistContributions VALUES (10, 5);
INSERT INTO ArtistContributions VALUES (11, 6);
INSERT INTO ArtistContributions VALUES (12, 6);
INSERT INTO ArtistContributions VALUES (13, 7);
INSERT INTO ArtistContributions VALUES (14, 7);
INSERT INTO ArtistContributions VALUES (15, 8);
INSERT INTO ArtistContributions VALUES (16, 8);
INSERT INTO ArtistContributions VALUES (17, 9);
INSERT INTO ArtistContributions VALUES (18, 9);
INSERT INTO ArtistContributions VALUES (19, 9);
INSERT INTO ArtistContributions VALUES (20, 9);
INSERT INTO ArtistContributions VALUES (21, 10);
INSERT INTO ArtistContributions VALUES (22, 10);
INSERT INTO ArtistContributions VALUES (23, 10);
INSERT INTO ArtistContributions VALUES (24, 10);