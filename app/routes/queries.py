from flask import Blueprint, render_template, request
from app.database import Database

queries_bp = Blueprint("query", __name__)


@queries_bp.route("/list_tables")
def list_tables():
    """List all tables in the database."""

    # >>>> TODO 1: Write a query to list all the tables in the database. <<<<

    query = """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = DATABASE()
        ORDER BY table_name
    """

    with Database() as db:
        tables = db.execute(query)
    return render_template("list_tables.html", tables=tables)


@queries_bp.route("/search_movie", methods=["POST"])
def search_movie():
    """Search for movies by name."""
    movie_name = request.form["movie_name"]

    # >>>> TODO 2: Search Motion Picture by Motion picture name. <<<<
    #              List the movie `name`, `rating`, `production` and `budget`.

    query = """
        SELECT NAME, rating, production, budget
        FROM MotionPicture
        WHERE NAME LIKE %s
        ORDER BY NAME
    """

    with Database() as db:
        movies = db.execute(query, (f"%{movie_name}%",))
    return render_template("search_results.html", movies=movies)


@queries_bp.route("/search_liked_movies", methods=["POST"])
def search_liked_movies():
    """Search for movies liked by a specific user."""
    user_email = request.form["user_email"]

    # >>>> TODO 3: Find the movies that have been liked by a specific user’s email. <<<<
    #              List the movie `name`, `rating`, `production` and `budget`.

    query = """
        SELECT m.NAME, m.rating, m.production, m.budget
        FROM Likes l
        JOIN MotionPicture m ON m.id = l.mpid
        WHERE l.uemail = %s
        ORDER BY m.NAME
    """

    with Database() as db:
        movies = db.execute(query, (user_email,))
    return render_template("search_results.html", movies=movies)


@queries_bp.route("/search_by_country", methods=["POST"])
def search_by_country():
    """Search for movies by country using the Location table."""
    country = request.form["country"]

    # >>>> TODO 4: Search motion pictures by their shooting location country. <<<<
    #              List only the motion picture names without any duplicates.

    query = """
        SELECT DISTINCT m.NAME
        FROM MotionPicture m
        JOIN Location l ON l.mpid = m.id
        WHERE l.country = %s
        ORDER BY m.NAME
    """

    with Database() as db:
        movies = db.execute(query, (country,))
    return render_template("search_results_by_country.html", movies=movies)


@queries_bp.route("/search_directors_by_zip", methods=["POST"])
def search_directors_by_zip():
    """Search for directors and the series they directed by zip code."""
    zip_code = request.form["zip_code"]

    # >>>> TODO 5: List all directors who have directed TV series shot in a specific zip code. <<<<
    #              List the director name and TV series name only without duplicates.

    query = """
        SELECT DISTINCT p.NAME, m.NAME
        FROM Role r
        JOIN People p ON p.id = r.pid
        JOIN Series s ON s.mpid = r.mpid
        JOIN MotionPicture m ON m.id = r.mpid
        JOIN Location l ON l.mpid = r.mpid
        WHERE r.role_name = 'Director'
          AND l.zip = %s
        ORDER BY p.NAME, m.NAME
    """

    with Database() as db:
        results = db.execute(query, (zip_code,))
    return render_template("search_directors_results.html", results=results)


@queries_bp.route("/search_awards", methods=["POST"])
def search_awards():
    """Search for award records where the award count is greater than `k`."""
    k = int(request.form["k"])

    # >>>> TODO 6: Find the people who have received more than “k” awards for a single motion picture in the same year. <<<<
    #              List the person `name`, `motion picture name`, `award year` and `award count`.

    query = """
        SELECT p.NAME, m.NAME, a.award_year, COUNT(*) AS award_count
        FROM Award a
        JOIN People p ON p.id = a.pid
        JOIN MotionPicture m ON m.id = a.mpid
        GROUP BY p.id, p.NAME, m.id, m.NAME, a.award_year
        HAVING COUNT(*) > %s
        ORDER BY award_count DESC, a.award_year DESC, p.NAME, m.NAME
    """

    with Database() as db:
        results = db.execute(query, (k,))
    return render_template("search_awards_results.html", results=results)


@queries_bp.route("/find_youngest_oldest_actors", methods=["GET"])
def find_youngest_oldest_actors():
    """
    Find the youngest and oldest actors based on the difference
    between the award year and their date of birth.
    """

    # >>>> TODO 7: Find the youngest and oldest actors to win at least one award. <<<<
    #              List the actor names and their age (at the time they received the award).
    #              The age should be computed from the person’s date of birth to the award winning year only.
    #              In case of a tie, list all of them.

    query = """
        SELECT DISTINCT p.NAME, (a.award_year - YEAR(p.dob)) AS age
        FROM Award a
        JOIN People p ON p.id = a.pid
        JOIN Role r ON r.mpid = a.mpid AND r.pid = a.pid
        WHERE r.role_name = 'Actor'
          AND p.dob IS NOT NULL
        ORDER BY age, p.NAME
    """

    with Database() as db:
        actors = db.execute(query)

    # Filter out actors with null ages (if any)
    actors = [actor for actor in actors if actor[1] is not None]
    if actors:
        min_age = min(actors, key=lambda x: x[1])[1]
        max_age = max(actors, key=lambda x: x[1])[1]
        youngest_actors = [actor for actor in actors if actor[1] == min_age]
        oldest_actors = [actor for actor in actors if actor[1] == max_age]
        return render_template(
            "actors_by_age.html",
            youngest_actors=youngest_actors,
            oldest_actors=oldest_actors,
        )
    else:
        return render_template(
            "actors_by_age.html", youngest_actors=[], oldest_actors=[]
        )


@queries_bp.route("/search_producers", methods=["POST"])
def search_producers():
    """
    Search for American producers based on a minimum box office collection and maximum budget.
    """
    box_office_min = float(request.form["box_office_min"])
    budget_max = float(request.form["budget_max"])

    # >>>> TODO 8: Find the American [USA] Producers who had a box office collection of more than or equal to “X” with a budget less than or equal to “Y”. <<<<
    #              List the producer `name`, `movie name`, `box office collection` and `budget`.

    query = """
        SELECT p.NAME, m.NAME, mv.boxoffice_collection, m.budget
        FROM Role r
        JOIN People p ON p.id = r.pid
        JOIN Movie mv ON mv.mpid = r.mpid
        JOIN MotionPicture m ON m.id = r.mpid
        WHERE r.role_name = 'Producer'
          AND p.nationality = 'USA'
          AND mv.boxoffice_collection >= %s
          AND m.budget <= %s
        ORDER BY mv.boxoffice_collection DESC, p.NAME, m.NAME
    """

    with Database() as db:
        results = db.execute(query, (box_office_min, budget_max))
    return render_template("search_producers_results.html", results=results)


@queries_bp.route("/search_multiple_roles", methods=["POST"])
def search_multiple_roles():
    """
    Search for people who have multiple roles in movies with a rating above a given threshold.
    """
    rating_threshold = float(request.form["rating_threshold"])

    # >>>> TODO 9: List the people who have played multiple roles in a motion picture where the rating is more than “X”. <<<<
    #              List the person’s `name`, `motion picture name` and `count of number of roles` for that particular motion picture.

    query = """
        SELECT p.NAME, m.NAME, COUNT(DISTINCT r.role_name) AS role_count
        FROM Role r
        JOIN People p ON p.id = r.pid
        JOIN MotionPicture m ON m.id = r.mpid
        WHERE m.rating > %s
        GROUP BY p.id, p.NAME, m.id, m.NAME
        HAVING COUNT(DISTINCT r.role_name) > 1
        ORDER BY role_count DESC, p.NAME, m.NAME
    """

    with Database() as db:
        results = db.execute(query, (rating_threshold,))
    return render_template("search_multiple_roles_results.html", results=results)


@queries_bp.route("/top_thriller_movies_boston", methods=["GET"])
def top_thriller_movies_boston():
    """Display the top 2 thriller movies in Boston based on rating."""

    # >>>> TODO 10: Find the top 2 rates thriller movies (genre is thriller) that were shot exclusively in Boston. <<<<
    #               This means that the movie cannot have any other shooting location.
    #               List the `movie names` and their `ratings`.

    query = """
        SELECT m.NAME, m.rating
        FROM MotionPicture m
        JOIN Genre g ON g.mpid = m.id
        WHERE g.genre_name = 'Thriller'
          AND EXISTS (
              SELECT 1
              FROM Location lb
              WHERE lb.mpid = m.id
                AND lb.city = 'Boston'
          )
          AND NOT EXISTS (
              SELECT 1
              FROM Location lo
              WHERE lo.mpid = m.id
                AND lo.city <> 'Boston'
          )
        ORDER BY m.rating DESC, m.NAME
        LIMIT 2
    """

    with Database() as db:
        results = db.execute(query)
    return render_template("top_thriller_movies_boston.html", results=results)


@queries_bp.route("/search_movies_by_likes", methods=["POST"])
def search_movies_by_likes():
    """
    Search for movies that have received more than a specified number of likes,
    where the liking users are below a certain age.
    """
    min_likes = int(request.form["min_likes"])
    max_age = int(request.form["max_age"])

    # >>>> TODO 11: Find all the movies with more than “X” likes by users of age less than “Y”. <<<<
    #               List the movie names and the number of likes by those age-group users.

    query = """
        SELECT m.NAME, COUNT(*) AS like_count
        FROM Likes l
        JOIN Users u ON u.email = l.uemail
        JOIN MotionPicture m ON m.id = l.mpid
        WHERE u.age < %s
        GROUP BY m.id, m.NAME
        HAVING COUNT(*) > %s
        ORDER BY like_count DESC, m.NAME
    """

    with Database() as db:
        results = db.execute(query, (max_age, min_likes))
    return render_template("search_movies_by_likes_results.html", results=results)


@queries_bp.route("/actors_marvel_warner", methods=["GET"])
def actors_marvel_warner():
    """
    List actors who have appeared in movies produced by both Marvel and Warner Bros.
    """

    # >>>> TODO 12: Find the actors who have played a role in both “Marvel” and “Warner Bros” productions. <<<<
    #               List the `actor names` and the corresponding `motion picture names`.

    query = """
        SELECT DISTINCT p.NAME, m.NAME
        FROM Role r
        JOIN People p ON p.id = r.pid
        JOIN MotionPicture m ON m.id = r.mpid
        WHERE r.role_name = 'Actor'
          AND m.production IN ('Marvel', 'Warner Bros')
          AND p.id IN (
              SELECT r2.pid
              FROM Role r2
              JOIN MotionPicture m2 ON m2.id = r2.mpid
              WHERE r2.role_name = 'Actor'
                AND m2.production IN ('Marvel', 'Warner Bros')
              GROUP BY r2.pid
              HAVING COUNT(DISTINCT m2.production) = 2
          )
        ORDER BY p.NAME, m.NAME
    """

    with Database() as db:
        results = db.execute(query)
    return render_template("actors_marvel_warner.html", results=results)


@queries_bp.route("/movies_higher_than_comedy_avg", methods=["GET"])
def movies_higher_than_comedy_avg():
    """
    Display movies whose rating is higher than the average rating of comedy movies.
    """

    # >>>> TODO 13: Find the motion pictures that have a higher rating than the average rating of all comedy (genre) motion pictures. <<<<
    #               Show the names and ratings in descending order of ratings.

    query = """
        SELECT m.NAME, m.rating
        FROM MotionPicture m
        WHERE m.rating > (
            SELECT AVG(mc.rating)
            FROM MotionPicture mc
            JOIN Genre g ON g.mpid = mc.id
            WHERE g.genre_name = 'Comedy'
        )
        ORDER BY m.rating DESC, m.NAME
    """

    with Database() as db:
        results = db.execute(query)
    return render_template("movies_higher_than_comedy_avg.html", results=results)


@queries_bp.route("/top_5_movies_people_roles", methods=["GET"])
def top_5_movies_people_roles():
    """
    Display the top 5 movies that involve the most people and roles.
    """

    # >>>> TODO 14: Find the top 5 movies with the highest number of people playing a role in that movie. <<<<
    #               Show the `movie name`, `people count` and `role count` for the movies.

    query = """
        SELECT m.NAME,
               COUNT(DISTINCT r.pid) AS people_count,
               COUNT(*) AS role_count
        FROM MotionPicture m
        JOIN Role r ON r.mpid = m.id
        GROUP BY m.id, m.NAME
        ORDER BY people_count DESC, role_count DESC, m.NAME
        LIMIT 5
    """

    with Database() as db:
        results = db.execute(query)
    return render_template("top_5_movies_people_roles.html", results=results)


@queries_bp.route("/actors_with_common_birthday", methods=["GET"])
def actors_with_common_birthday():
    """
    Find pairs of actors who share the same birthday.
    """

    # >>>> TODO 15: Find actors who share the same birthday. <<<<
    #               List the actor names (actor 1, actor 2) and their common birthday.

    query = """
        SELECT p1.NAME AS actor_1, p2.NAME AS actor_2, p1.dob
        FROM People p1
        JOIN People p2 ON p1.dob = p2.dob AND p1.id < p2.id
        WHERE p1.dob IS NOT NULL
          AND EXISTS (
              SELECT 1
              FROM Role r1
              WHERE r1.pid = p1.id AND r1.role_name = 'Actor'
          )
          AND EXISTS (
              SELECT 1
              FROM Role r2
              WHERE r2.pid = p2.id AND r2.role_name = 'Actor'
          )
        ORDER BY p1.dob, actor_1, actor_2
    """

    with Database() as db:
        results = db.execute(query)
    return render_template("actors_with_common_birthday.html", results=results)


@queries_bp.route("/top_production_by_genre", methods=["GET"])
def top_production_by_genre():
    """
    Display the top production companies for each genre based on the number of movies with above-average ratings.
    """
    # >>>> TODO 16: For each genre, find the production companies that have produced at least 2 movies with ratings above the average rating for that genre. <<<<
    #               List the `production company name`, `genre name` and the `count of movies` that meet the criteria, ordered by the count of movies in descending order.

    query = """
        SELECT m.production, g.genre_name, COUNT(*) AS movie_count
        FROM MotionPicture m
        JOIN Genre g ON g.mpid = m.id
        WHERE m.rating > (
            SELECT AVG(m2.rating)
            FROM MotionPicture m2
            JOIN Genre g2 ON g2.mpid = m2.id
            WHERE g2.genre_name = g.genre_name
        )
        GROUP BY m.production, g.genre_name
        HAVING COUNT(*) >= 2
        ORDER BY movie_count DESC, m.production, g.genre_name
    """

    with Database() as db:
        results = db.execute(query)
    return render_template(
        "generic_results.html", results=results, title="Consistent Genre Leaders"
    )


@queries_bp.route("/versatile_talent", methods=["GET"])
def versatile_talent():
    """
    Display people who have won awards for acting, directing, and producing.
    """
    # >>>> TODO 17: Find the people who have won awards and performed as an actor, director, and producer. <<<<
    #               List the person’s `name` and `nationality`.

    query = """
        SELECT p.NAME, p.nationality
        FROM People p
        WHERE EXISTS (
            SELECT 1
            FROM Award a
            WHERE a.pid = p.id
        )
          AND EXISTS (
            SELECT 1
            FROM Role r
            WHERE r.pid = p.id AND r.role_name = 'Actor'
        )
          AND EXISTS (
            SELECT 1
            FROM Role r
            WHERE r.pid = p.id AND r.role_name = 'Director'
        )
          AND EXISTS (
            SELECT 1
            FROM Role r
            WHERE r.pid = p.id AND r.role_name = 'Producer'
        )
        ORDER BY p.NAME
    """

    with Database() as db:
        results = db.execute(query)
    return render_template(
        "generic_results.html",
        results=results,
        title="Versatile Talent (Triple Threats)",
    )


@queries_bp.route("/high_roi_movies", methods=["GET"])
def high_roi_movies():
    """
    Display the top 5 movies shot in the USA with the highest return on investment (ROI) compared to the average ROI of Marvel movies.
    """
    # >>>> TODO 18: Find the top 5 movies shot in the USA with the highest return on investment (ROI), where ROI is defined as box office collection divided by budget. <<<<
    #               Only include movies that have an ROI greater than the average ROI of all Marvel movies

    query = """
        SELECT m.NAME,
               mv.boxoffice_collection,
               m.budget,
               (mv.boxoffice_collection / m.budget) AS roi
        FROM MotionPicture m
        JOIN Movie mv ON mv.mpid = m.id
        WHERE m.budget > 0
          AND EXISTS (
              SELECT 1
              FROM Location l
              WHERE l.mpid = m.id
                AND l.country = 'USA'
          )
          AND (mv.boxoffice_collection / m.budget) > (
              SELECT AVG(mv2.boxoffice_collection / m2.budget)
              FROM MotionPicture m2
              JOIN Movie mv2 ON mv2.mpid = m2.id
              WHERE m2.production = 'Marvel'
                AND m2.budget > 0
          )
        ORDER BY roi DESC, m.NAME
        LIMIT 5
    """

    with Database() as db:
        results = db.execute(query)
    return render_template(
        "generic_results.html", results=results, title="Highest ROI (vs Marvel Average)"
    )


@queries_bp.route("/super_fans", methods=["POST"])
def super_fans():
    """
    Find users who have liked all movies from a specific production company.
    """
    # >>>> TODO 19: Find the users who have liked all the movies produced by a specific production company. <<<<
    #               List the user `name` and `email`.

    production = request.form["production"]
    query = """
        SELECT u.NAME, u.email
        FROM Users u
        WHERE EXISTS (
            SELECT 1
            FROM MotionPicture mp
            WHERE mp.production = %s
        )
          AND NOT EXISTS (
            SELECT 1
            FROM MotionPicture mp
            WHERE mp.production = %s
              AND NOT EXISTS (
                  SELECT 1
                  FROM Likes l
                  WHERE l.uemail = u.email
                    AND l.mpid = mp.id
              )
        )
        ORDER BY u.NAME
    """

    with Database() as db:
        results = db.execute(query, (production, production))
    return render_template(
        "generic_results.html", results=results, title=f"Super-fans of {production}"
    )


@queries_bp.route("/awarded_series_growth", methods=["GET"])
def awarded_series_growth():
    """
    Display TV series that have won awards and have a season count above the average, ordered by season count in descending order.
    """
    # >>>> TODO 20: Find the TV series that have won at least one award and have a season count above the average season count of all TV series. <<<<
    #               List the TV series `name`, `season count` and the `number of awards won`, ordered by season count in descending order.

    query = """
        SELECT m.NAME,
               s.season_count,
               COUNT(*) AS award_count
        FROM MotionPicture m
        JOIN Series s ON s.mpid = m.id
        JOIN Award a ON a.mpid = m.id
        WHERE s.season_count > (
            SELECT AVG(s2.season_count)
            FROM Series s2
        )
        GROUP BY m.id, m.NAME, s.season_count
        ORDER BY s.season_count DESC, award_count DESC, m.NAME
    """

    with Database() as db:
        results = db.execute(query)
    return render_template(
        "generic_results.html",
        results=results,
        title="Award-Winning Long-Running Series",
    )
