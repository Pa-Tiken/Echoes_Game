"""
Echoes of the Forgotten - Система здоровья
Управление Свечами Памяти и Волей
"""


class HealthSystem:
    """Система здоровья персонажа"""
    
    def __init__(self, max_candles=3):
        """Инициализация системы здоровья
        
        Args:
            max_candles: Максимальное количество свечей
        """
        self.max_candles = max_candles
        self.current_candles = max_candles
        self.candle_health = 3  # Каждая свеча имеет 3 стадии
        
        # Воля (для особых способностей)
        self.max_will = 3
        self.current_will = max_candles
        self.will_regen_rate = 0.5  # За одну секунду восстанавливается 0.5 Воли
        self.will_timer = 0
    
    @property
    def total_hp(self):
        """Получить общее здоровье"""
        return self.current_candles * self.candle_health
    
    @property
    def max_hp(self):
        """Получить максимальное здоровье"""
        return self.max_candles * self.candle_health
    
    def take_damage(self, amount):
        """Получить урон
        
        Args:
            amount: Количество урона
            
        Returns:
            True если персонаж мёртв
        """
        # Сначала повреждаем текущую свечу
        damage_left = amount
        
        while damage_left > 0 and self.current_candles > 0:
            if self.candle_health >= damage_left:
                self.candle_health -= damage_left
                damage_left = 0
            else:
                damage_left -= self.candle_health
                self.current_candles -= 1
                self.candle_health = 3
        
        return self.is_dead()
    
    def heal(self, amount):
        """Восстановить здоровье
        
        Args:
            amount: Количество исцеления
        """
        current_hp = self.total_hp
        current_hp += amount
        
        if current_hp > self.max_hp:
            current_hp = self.max_hp
        
        # Распределяем здоровье по свечам
        self.current_candles = current_hp // self.candle_health
        remainder = current_hp % self.candle_health
        
        if self.current_candles < self.max_candles:
            self.candle_health = remainder if remainder > 0 else self.candle_health
        else:
            self.current_candles = self.max_candles
            self.candle_health = self.candle_health
    
    def add_candle(self):
        """Добавить новую Свечу Памяти"""
        if self.max_candles < 10:  # Максимум 10 свечей
            self.max_candles += 1
            self.current_candles = self.max_candles
            self.candle_health = 3
            print(f"✨ Добавлена новая Свеча Памяти! Всего: {self.max_candles}")
    
    def use_will(self, amount=1):
        """Использовать Волю
        
        Args:
            amount: Количество Воли
            
        Returns:
            True если достаточно Воли
        """
        if self.current_will >= amount:
            self.current_will -= amount
            return True
        return False
    
    def restore_will(self, amount):
        """Восстановить Волю
        
        Args:
            amount: Количество Воли
        """
        self.current_will += amount
        if self.current_will > self.max_will:
            self.current_will = self.max_will
    
    def update(self, dt):
        """Обновить систему здоровья
        
        Args:
            dt: Дельта-время
        """
        # Восстанавливаем Волю со временем
        self.will_timer += dt
        if self.will_timer >= 1.0:
            self.restore_will(self.will_regen_rate)
            self.will_timer = 0
    
    def restore_full(self):
        """Полное восстановление (в святилище)"""
        self.current_candles = self.max_candles
        self.candle_health = 3
        self.current_will = self.max_will
        print("✨ Полное восстановление в Святилище Света!")
    
    def is_dead(self):
        """Проверить мёртв ли персонаж"""
        return self.current_candles <= 0
    
    def get_health_percentage(self):
        """Получить процент здоровья (0-1)"""
        return max(0, self.total_hp / self.max_hp) if self.max_hp > 0 else 0
    
    def debug_info(self):
        """Получить отладочную информацию"""
        return f"Свечи: {self.current_candles}/{self.max_candles} (Стадия: {self.candle_health}) | Воля: {self.current_will:.1f}/{self.max_will}"
