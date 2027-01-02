import reactHooks from 'eslint-plugin-react-hooks'
import { defineConfig } from 'eslint/config'
import ts from 'typescript-eslint'

export default defineConfig(
  { ignores: ['dist'] },
  ts.configs.recommendedTypeChecked,
  { languageOptions: { parserOptions: { projectService: true } } },
  reactHooks.configs.flat.recommended,
  { files: ['**/*.js'], ...ts.configs.disableTypeChecked },
  // No teste, função async sem await imita o servidor
  { files: ['**/*.test.*'], rules: { '@typescript-eslint/require-await': 'off' } },
)
