import logging
from abc import ABC, abstractmethod


class SingletonMeta(type):
    
    # Protected Class Attribute (Empty Dictionary)
    _instances = {}  # noqa: RUF012

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
            
        return cls._instances[cls]


class EnterpriseLogger(metaclass=SingletonMeta):
    def __init__(self):
        self.logger = logging.getLogger("FC-Engine")
        self.logger.setLevel(logging.DEBUG)
        

        if not self.logger.handlers:
           
            file_handler = logging.FileHandler("club_operations.log")
            stream_handler = logging.StreamHandler()
            
            formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
            
            file_handler.setFormatter(formatter)
            stream_handler.setFormatter(formatter)
            
            self.logger.addHandler(file_handler)
            self.logger.addHandler(stream_handler)

class LoggableMixin:

    @property
    def _log(self):
        return EnterpriseLogger().logger

    def log_info(self, message):
        self._log.info(f"[{self.__class__.__name__}] {message}")

    def log_error(self, message):
        self._log.error(f"[{self.__class__.__name__}] {message}")
        
        
        
# 4. Abstraction (التجريد)
class SportsEntity(ABC, LoggableMixin):
    """كلاس مجرد يمثل أي كيان رياضي (لا يمكن إنشاء كائن منه مباشرة)"""
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def display_role(self) :
        pass
    
    
    
    
    
# 5. Interface-like Mixin (للوراثة المتعددة)
class Contractable:
    """أي شخص يمكن التعاقد معه"""
    def __init__(self, contract_years: int):
        self.contract_years = contract_years

    def renew_contract(self, years: int):
        self.contract_years += years

# 6. Inheritance, Encapsulation, Properties, & Magic Methods
class Player(SportsEntity, Contractable): # Multiple Inheritance
    def __init__(self, name: str, position: str, salary: float, contract_years: int, shirt_number: int):
        SportsEntity.__init__(self, name)
        Contractable.__init__(self, contract_years)
        self.position = position
        
        # Encapsulation (متغيرات خاصة ومحمية)
        self.__salary = 0.0  # Private (لا يمكن الوصول إليه من الخارج)
        self.salary = salary # سيستدعي الـ Setter للتحقق
        
        self._shirt_number = shirt_number # Protected

        self.log_info(f"Player {self.name} signed successfully.")

    # Encapsulation: Getter & Setter via @property
    @property
    def salary(self):
        return self.__salary

    @salary.setter
    def salary(self, value):
        if value < 0:
            self.log_error(f"Failed to set negative salary for {self.name}")
            raise ValueError("Salary cannot be negative")
        self.__salary = value

    # Polymorphism: Method Overriding (إعادة تعريف الدالة المجردة)
    def display_role(self):
        return f"Plays as {self.position}"

    # Class Method: بناء كائن من نص (Factory Pattern)
    @classmethod
    def from_string(cls, data_string: str):
        """تخيل أن البيانات قادمة هكذا: 'Messi-Forward-1000000-2-10'"""
        name, pos, sal, years, shirt = data_string.split('-')
        return cls(name, pos, float(sal), int(years), int(shirt))

    # Static Method: دالة مساعدة لا تعتمد على حالة الكائن
    @staticmethod
    def is_valid_shirt_number(number: int):
        return 1 <= number <= 99

    # Magic Methods (Dunder Methods) لتعدد الأشكال
    def __str__(self):
        """كيف يظهر الكائن عند طباعته كـ نص"""
        return f"[{self._shirt_number}] {self.name} ({self.position})"

    def __eq__(self, other):
        """مقارنة لاعبين ببعضهما (تعدد الأشكال لعملية المساواة)"""
        if isinstance(other, Player):
            return self.name == other.name and self.position == other.position
        return False


class Manager(SportsEntity, Contractable):
    def __init__(self, name: str, tactic: str, contract_years: int):
        SportsEntity.__init__(self, name)
        Contractable.__init__(self, contract_years)
        self.tactic = tactic
        self.log_info(f"Manager {self.name} hired.")

    def display_role(self):
        return f"Manages the team using {self.tactic} tactic"
    
    

class TeamStatistics:
    """Composition: كلاس يعيش ويموت مع كلاس Team"""
    def __init__(self):
        self.matches_played = 0
        self.wins = 0
        self.goals_scored = 0

    def add_match_result(self, is_win: bool, goals: int):
        self.matches_played += 1
        if is_win:
            self.wins += 1
        self.goals_scored += goals

class Team(LoggableMixin):
    def __init__(self, name: str, manager: Manager):
        self.name = name
        self.manager = manager           # Aggregation (المدرب)
        self._players = []               # Aggregation (اللاعبين)
        self.stats = TeamStatistics()    # Composition (الإحصائيات)
        
        self.log_info(f"Team '{self.name}' created with Manager '{self.manager.name}'.")

    def add_player(self, player: Player):
        if not isinstance(player, Player):
            self.log_error("Attempted to add a non-player to the team.")
            raise TypeError("Must be a Player object")
        
        self._players.append(player)
        self.log_info(f"Added player {player.name} to {self.name}.")

    # Magic Methods المتقدمة لجعل الكلاس يتصرف كأنه قائمة (List)
    def __len__(self):
        """يسمح باستخدام len(team) لمعرفة عدد اللاعبين"""
        return len(self._players)

    def __getitem__(self, index):
        """يسمح بالوصول للاعب عن طريق الاندكس team[0]"""
        return self._players[index]
        
    def __iter__(self):
        """يسمح باستخدام حلقة for للمرور على اللاعبين for player in team"""
        return iter(self._players)

    def total_payroll(self):
        """حساب إجمالي الرواتب"""
        return sum(player.salary for player in self._players)
    
    
    
if __name__ == "__main__":
    print("--- 1. Testing Class Methods & Instantiation ---")
    # إنشاء لاعبين (استخدام الطريقة العادية و Factory Method)
    p1 = Player("Lionel Messi", "RW", 500000.0, 2, 10)
    p2 = Player.from_string("Neymar Jr-LW-400000.0-3-11")
    
    # محاولة كسر الكبسلة (سيتم اصطيادها بالـ Logger والـ Exception)
    try:
        p1.salary = -5000
    except ValueError as e:
        print(f"Exception Caught: {e}")

    print("\n--- 2. Testing Aggregation & Composition ---")
    coach = Manager("Pep Guardiola", "Tiki-Taka", 3)
    dream_team = Team("FC Dreamers", coach)
    
    dream_team.add_player(p1)
    dream_team.add_player(p2)
    
    print("\n--- 3. Testing Magic Methods ---")
    print(f"Team Size: {len(dream_team)} players") # __len__
    print(f"First Player: {dream_team[0]}")        # __getitem__ and __str__
    
    print("\n--- 4. Testing Polymorphism ---")
    entities = [p1, coach]
    for entity in entities:
        # كلاهما يمتلك الدالة لكن التنفيذ يختلف (تعدد الأشكال)
        print(f"{entity.name} -> {entity.display_role()}")

    print("\n--- 5. Verifying Singleton Logger ---")
    # التأكد من أن جميع الكلاسات تستخدم نفس الكاميرا (نفس الـ Memory Address)
    print(p1._log is dream_team._log) # سيطبع True    
    
                