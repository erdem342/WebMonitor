import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import App from './App'

const mockSites = [
  {
    id: 1,
    name: 'Google',
    url: 'https://www.google.com',
    is_active: true,
  },
]

const mockStatistics = {
  site_name: 'Google',
  total_checks: 5,
  successful_checks: 5,
  failed_checks: 0,
  availability_percent: 100,
  average_response_time: 120,
  last_status: true,
}

const mockGlobalStatistics = {
  total_sites: 1,
  total_checks: 5,
  successful_checks: 5,
  failed_checks: 0,
  average_response_time: 120,
}


function mockFetch() {
  global.fetch = vi.fn(async (url, options = {}) => {
    // Статистика конкретного сайта — проверяем раньше общей
    if (url.endsWith('/sites/1/statistics')) {
      return {
        ok: true,
        json: async () => mockStatistics,
      }
    }

    // Добавление сайта
    if (url.endsWith('/sites') && options.method === 'POST') {
      return {
        ok: true,
        status: 201,
        json: async () => ({
          id: 2,
          name: 'Example',
          url: 'https://example.com',
        }),
      }
    }

    // Получение списка сайтов
    if (url.endsWith('/sites') && !options.method) {
      return {
        ok: true,
        json: async () => mockSites,
      }
    }

    // Общая статистика
    if (url.endsWith('/statistics')) {
      return {
        ok: true,
        json: async () => mockGlobalStatistics,
      }
    }

    // Удаление сайта
    if (url.endsWith('/sites/1') && options.method === 'DELETE') {
      return {
        ok: true,
        json: async () => ({
          message: 'Сайт успешно удалён',
        }),
      }
    }

    return {
      ok: true,
      json: async () => [],
    }
  })
}


describe('WebMonitor interface', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn())
    vi.stubGlobal('alert', vi.fn())
    vi.stubGlobal('confirm', vi.fn(() => true))
    mockFetch()
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    vi.restoreAllMocks()
  })

  it('renders application heading', async () => {
    render(<App />)

    expect(
      screen.getByText('WebMonitor')
    ).toBeInTheDocument()

    await waitFor(() => {
      expect(screen.getByText('Google')).toBeInTheDocument()
    })
  })

  it('opens the site creation form', async () => {
    const user = userEvent.setup()

    render(<App />)

    await user.click(
      screen.getByRole('button', { name: /добавить сайт/i })
    )

    expect(
      screen.getByPlaceholderText('Название сайта')
    ).toBeInTheDocument()

    expect(
      screen.getByPlaceholderText('https://example.com')
    ).toBeInTheDocument()
  })


it('displays site information and statistics', async () => {
  render(<App />)

  expect(await screen.findByText('Google')).toBeInTheDocument()
  expect(screen.getByText('Online')).toBeInTheDocument()

  expect(screen.getAllByText('120 мс')).toHaveLength(2)
})


  it('sends a request when adding a site', async () => {
    const user = userEvent.setup()

    render(<App />)

    await user.click(
      screen.getByRole('button', { name: /добавить сайт/i })
    )

    await user.type(
      screen.getByPlaceholderText('Название сайта'),
      'Example'
    )

    await user.type(
      screen.getByPlaceholderText('https://example.com'),
      'https://example.com'
    )

    await user.click(
      screen.getByRole('button', { name: 'Сохранить' })
    )

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith(
        'http://127.0.0.1:8000/sites',
        expect.objectContaining({
          method: 'POST',
        })
      )
    })
  })

  it('shows an error when adding a site fails', async () => {
    global.fetch.mockImplementation(async (url, options = {}) => {
      if (url.endsWith('/sites') && options.method === 'POST') {
        return {
          ok: false,
          json: async () => ({
            detail: 'Этот сайт уже добавлен',
          }),
        }
      }

      if (url.endsWith('/sites')) {
        return {
          ok: true,
          json: async () => mockSites,
        }
      }

      if (url.endsWith('/statistics')) {
        return {
          ok: true,
          json: async () => mockGlobalStatistics,
        }
      }

      if (url.endsWith('/sites/1/statistics')) {
        return {
          ok: true,
          json: async () => mockStatistics,
        }
      }

      return {
        ok: true,
        json: async () => [],
      }
    })

    const user = userEvent.setup()

    render(<App />)

    await user.click(
      screen.getByRole('button', { name: /добавить сайт/i })
    )

    await user.type(
      screen.getByPlaceholderText('Название сайта'),
      'Google'
    )

    await user.type(
      screen.getByPlaceholderText('https://example.com'),
      'https://www.google.com'
    )

    await user.click(
      screen.getByRole('button', { name: 'Сохранить' })
    )

    await waitFor(() => {
      expect(window.alert).toHaveBeenCalledWith(
        'Этот сайт уже добавлен'
      )
    })
  })

  it('deletes a site after confirmation', async () => {
    const user = userEvent.setup()

    render(<App />)

    await screen.findByText('Google')

    await user.click(
      screen.getByRole('button', { name: 'Удалить' })
    )

    expect(window.confirm).toHaveBeenCalled()

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith(
        'http://127.0.0.1:8000/sites/1',
        { method: 'DELETE' }
      )
    })
  })
})