import { cleanup } from '@testing-library/react'
import { afterEach, beforeEach } from 'vitest'

beforeEach(() => history.replaceState(null, '', '/'))
afterEach(cleanup)
