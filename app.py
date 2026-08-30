import random,requests
from flask import Flask,render_template,request
from datetime import datetime
from zoneinfo import ZoneInfo

from src import config

app = Flask(__name__)

# config.pyに定義されている、SQLAlchemyの初期化処理を呼び出す。
config.init_sql_alchemy(app)

db = config.db

class Recipe(db.Model):
    __tablename__= "recipe"
    id = db.Column(db.Integer,primary_key=True)
    name = db.Column(db.String(100),nullable=False)

with app.app_context():
    db.create_all()

    if Recipe.query.count() == 0:
        recipes = [
            Recipe(name="カレー"),
            Recipe(name="親子丼"),
            Recipe(name="麻婆豆腐"),
            Recipe(name="ハンバーグ"),
            Recipe(name="焼きそば"),
            Recipe(name="生姜焼き"),
            Recipe(name="オムライス"),
            Recipe(name="肉じゃが"),
            Recipe(name="豚キムチ"),
            Recipe(name="照り焼き")
        ]

        db.session.add_all(recipes)
        db.session.commit()
    
@app.route("/", methods=["GET", "POST"])
def recipe():
    days = None
    result_recipes = []
    weather_list = []
    recommended_date = None
    min_rain = None

    if request.method == "POST":
        days = int(request.form["days"])

        start_date = request.form["start_date"]
        start_date = datetime.strptime(start_date, "%Y-%m-%d").date()

        #今日から献立開始日までの日数
        today = datetime.now(ZoneInfo("Asia/Tokyo")).date()
        difference = start_date - today
        days_until_start = difference.days

        #天気の取得
        dates,rain_probabilities = get_weather()

        #買い物日候補日
        show_dates = dates[:days_until_start + 1]
        show_rain = rain_probabilities[:days_until_start + 1]
        
        #降水確率低い日の算出
        min_rain = min(show_rain)
        min_index = show_rain.index(min_rain)
        recommended_date = show_dates[min_index]

        weather_list = list(zip(show_dates, show_rain))
        #レシピ
        recipes = Recipe.query.all()

        if days <= len(recipes):
            result_recipes = random.sample(recipes, days)

    return render_template(
        "index.html",
        days=days,
        result_recipes=result_recipes,
        weather_list=weather_list,
        recommended_date=recommended_date,
        min_rain=min_rain
    )

#天気の取得
def get_weather():
    url = "https://api.open-meteo.com/v1/forecast?latitude=43.06&longitude=141.35&daily=weather_code,precipitation_probability_max&timezone=Asia%2FTokyo"
    
    response = requests.get(url)
    data = response.json()
    
    daily = data["daily"]
    dates = daily["time"]
    rain_probabilities = daily["precipitation_probability_max"]

    weather_list = zip(dates, rain_probabilities)

    return dates,rain_probabilities