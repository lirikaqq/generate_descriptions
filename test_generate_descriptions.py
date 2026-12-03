
import unittest
from unittest.mock import Mock, patch

import generate_descriptions as app


class GenerateDescriptionTests(unittest.TestCase):

    @patch("generate_descriptions.API_KEY", "test-api-key")
    @patch("generate_descriptions.time.sleep")
    @patch("generate_descriptions.requests.post")
    def test_successful_response(self, mock_post, mock_sleep):
        response = Mock()
        response.status_code = 200
        response.json.return_value = {
            "choices": [
                {"message": {"content": "Красивое описание товара."}}
            ]
        }
        mock_post.return_value = response

        result = app.generate_description("Чашка", "Керамика")

        self.assertEqual(result, "Красивое описание товара.")
        mock_post.assert_called_once()

    @patch("generate_descriptions.API_KEY", "test-api-key")
    @patch("generate_descriptions.time.sleep")
    @patch("generate_descriptions.requests.post")

    def test_retry_after_server_error(self, mock_post, mock_sleep):
        failed_response = Mock()
        failed_response.status_code = 500

        successful_response = Mock()
        successful_response.status_code = 200
        successful_response.json.return_value = {
            "choices": [
                {"message": {"content": "Надёжное описание."}}
            ]
        }

        mock_post.side_effect = [
            failed_response,
            successful_response,
        ]

        result = app.generate_description("Чашка", "Керамика")

        self.assertEqual(result, "Надёжное описание.")
        self.assertEqual(mock_post.call_count, 2)
        mock_sleep.assert_called_once_with(2)



    @patch("generate_descriptions.API_KEY", "test-api-key")
    @patch("generate_descriptions.requests.post")
    def test_authentication_error(self, mock_post):
        response = Mock()
        response.status_code = 401
        response.raise_for_status.side_effect = (
            __import__("requests").exceptions.HTTPError()
        )
        mock_post.return_value = response

        result = app.generate_description("Чашка", "Керамика")

        self.assertIsNone(result)
        mock_post.assert_called_once()

    @patch("generate_descriptions.API_KEY", None)
    @patch("generate_descriptions.requests.post")
    def test_missing_api_key(self, mock_post):
        with self.assertRaises(RuntimeError):
            app.generate_description("Чашка", "Керамика")

        mock_post.assert_not_called()

    
    @patch("generate_descriptions.API_KEY", "test-api-key")
    @patch("generate_descriptions.time.sleep")
    @patch("generate_descriptions.requests.post")
    def test_all_retries_fail(self, mock_post, mock_sleep):
        response = Mock()
        response.status_code = 500
        response.raise_for_status.side_effect = (
            app.requests.exceptions.HTTPError("Server error")
        )
        mock_post.return_value = response

        result = app.generate_description("Чашка", "Керамика")

        self.assertIsNone(result)
        self.assertEqual(mock_post.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)


    @patch("generate_descriptions.pd.read_excel")
    def test_missing_excel_file(self, mock_read_excel):
        mock_read_excel.side_effect = FileNotFoundError

        # Программа должна обработать отсутствие файла без падения.
        app.main()

        mock_read_excel.assert_called_once_with(app.INPUT_FILE)

    @patch("generate_descriptions.pd.read_excel")
    def test_missing_required_columns(self, mock_read_excel):
        mock_read_excel.return_value = app.pd.DataFrame(
            {"title": ["Чашка"]}
        )

        app.main()

        mock_read_excel.assert_called_once_with(app.INPUT_FILE)

    @patch("generate_descriptions.API_KEY", "test-api-key")
    @patch("generate_descriptions.generate_description")
    @patch("generate_descriptions.pd.read_excel")
    def test_existing_description_is_preserved(
        self, mock_read_excel, mock_generate
    ):
        df = app.pd.DataFrame({
            "name": ["Чашка"],
            "features": ["Керамика"],
            "description": ["Уже готовое описание"],
        })
        mock_read_excel.return_value = df

        with patch.object(df, "to_excel") as mock_to_excel:
            app.main()

        # Генерация не должна вызываться для готового описания.
        mock_generate.assert_not_called()

        # Результат должен сохраниться в Excel.
        mock_to_excel.assert_called_once_with(
            app.OUTPUT_FILE,
            index=False,
        )

        self.assertEqual(
            df.at[0, "description"],
            "Уже готовое описание",
        )



if __name__ == "__main__":
    unittest.main()
