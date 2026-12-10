"""
Модуль: tests/test_smart_wardrobe.py
Назначение: Unit- и интеграционные тесты для логики анализатора состава ткани
и работы с SQLite через DatabaseManager (с изолированной временной БД).

Запуск из командной строки:
    python -m unittest discover -s tests -v
или:
    pytest -v
"""
import gc
import os
import tempfile
import unittest

from database import DatabaseManager
from features.fabric_analyzer import evaluate_fabric_composition


class TestFabricCompositionUnit(unittest.TestCase):
    """Unit-тесты чистой функции evaluate_fabric_composition (без БД и GUI)."""

    def test_pure_cashmere_and_silk(self) -> None:
        care_cashmere, notes_cashmere = evaluate_fabric_composition({"cashmere": 100})
        self.assertIn("кашемир", notes_cashmere.lower())
        self.assertIn("горизонтально", care_cashmere.lower())

        care_silk, notes_silk = evaluate_fabric_composition({"silk": 100})
        self.assertIn("шёлк", notes_silk.lower())
        self.assertIn("не выкручивать", care_silk.lower())

    def test_pure_merino_wool_and_tweed(self) -> None:
        care_merino, notes_merino = evaluate_fabric_composition({"merino": 100})
        self.assertIn("меринос", notes_merino.lower())
        self.assertIn("30°c", care_merino.lower())

        care_wool, notes_wool = evaluate_fabric_composition({"wool": 100})
        self.assertIn("шерсть", notes_wool.lower())
        self.assertIn("30°c", care_wool.lower())

        care_tweed, notes_tweed = evaluate_fabric_composition({"tweed": 100})
        self.assertIn("твид", notes_tweed.lower())
        self.assertIn("химчистка", care_tweed.lower())

    def test_tweed_and_blended_wool(self) -> None:
        care_tweed, notes_tweed = evaluate_fabric_composition({"tweed": 50, "wool": 50})
        self.assertIn("химчистка", care_tweed.lower())
        self.assertIn("твидов", notes_tweed.lower())

        care_blend, notes_blend = evaluate_fabric_composition({
            "merino": 40,
            "wool": 30,
            "elastane": 5,
            "synthetic": 25,
        })
        self.assertIn("30°c", care_blend.lower())
        self.assertIn("меньше садится", notes_blend.lower())

    def test_synthetic_dominant_and_invalid_sum(self) -> None:
        care_syn, notes_syn = evaluate_fabric_composition({"synthetic": 70, "elastane": 30})
        self.assertIn("машинная", care_syn.lower())
        self.assertIn("прочность", notes_syn.lower())

        with self.assertRaises(ValueError):
            evaluate_fabric_composition({"wool": 60, "silk": 20})


class TestDatabaseIntegration(unittest.TestCase):
    """Интеграционные тесты DatabaseManager на отдельной временной SQLite-базе."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_db_path = os.path.join(self.temp_dir.name, "test_smart_wardrobe.db")
        self.db = DatabaseManager(db_path=self.test_db_path)

    def tearDown(self) -> None:
        # Освобождаем ссылки на DatabaseManager и вызываем сборщик мусора,
        # чтобы Windows снял блокировку с файла SQLite перед удалением временной папки.
        if hasattr(self, "db"):
            del self.db
        gc.collect()
        try:
            self.temp_dir.cleanup()
        except PermissionError:
            # На Windows файл БД иногда ещё удерживается антивирусом/дескриптором доли секунды
            pass

    def test_auth_errors_and_registration(self) -> None:
        # Неверный пароль не должен пускать
        self.assertIsNone(self.db.authenticate_user("Джейсон Стэтхэм", "wrong_pass"))

        # Регистрация нового пользователя и проверка дубликата
        new_user_id, err = self.db.register_user("Новый Портной", "pass123")
        self.assertIsNone(err)
        self.assertIsNotNone(new_user_id)

        dup_id, dup_err = self.db.register_user("Новый Портной", "pass123")
        self.assertIsNone(dup_id)
        self.assertIsNotNone(dup_err)


    def test_pattern_deletion_sets_null_on_wardrobe_item(self) -> None:
        user = self.db.authenticate_user("Джейсон Стэтхэм", "1234")
        user_id = user["user_id"]

        self.db.add_pattern(user_id, "Временное лекало", "Куртка", "50", 2.1)
        patterns = self.db.get_patterns(user_id)
        target_pattern = next(p for p in patterns if p["name"] == "Временное лекало")
        pid = target_pattern["pattern_id"]

        self.db.add_wardrobe_item(user_id, "Куртка с лекалом", "Куртка", "Осень", "Хаки", pid)
        self.db.delete_pattern(pid)

        items = self.db.get_wardrobe_items(user_id)
        jacket = next(i for i in items if i["title"] == "Куртка с лекалом")
        self.assertIsNone(jacket["pattern_id"])
        self.assertEqual(jacket["pattern_name"], "—")

    def test_auth_patterns_wardrobe_and_fabric_crud(self) -> None:
        user = self.db.authenticate_user("Джейсон Стэтхэм", "1234")
        self.assertIsNotNone(user)
        user_id = user["user_id"]

        # Проверяем демо-лекала и вещи
        patterns = self.db.get_patterns(user_id)
        self.assertGreaterEqual(len(patterns), 2)
        pattern_id = patterns[0]["pattern_id"]

        # Добавляем вещь, привязанную к лекалу
        self.db.add_wardrobe_item(user_id, "Тестовый жакет", "Жакет", "Весна", "Синий", pattern_id)
        items = self.db.get_wardrobe_items(user_id)
        self.assertTrue(any(row["title"] == "Тестовый жакет" and row["pattern_id"] == pattern_id for row in items))

        # Сохраняем и читаем анализ состава ткани в fabric_analyses
        fibers = {"merino": 60, "cashmere": 10, "wool": 15, "silk": 5, "elastane": 5, "synthetic": 5}
        care, notes = evaluate_fabric_composition(fibers)
        analysis_id = self.db.add_fabric_analysis(user_id, fibers, care, notes)
        analyses = self.db.get_fabric_analyses(user_id)
        self.assertEqual(len(analyses), 1)
        self.assertEqual(analyses[0]["analysis_id"], analysis_id)
        self.assertEqual(analyses[0]["merino_pct"], 60)

        # Удаляем анализ и проверяем очистку
        self.db.delete_fabric_analysis(analysis_id)
        self.assertEqual(len(self.db.get_fabric_analyses(user_id)), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
