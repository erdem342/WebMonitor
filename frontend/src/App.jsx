
import { useEffect, useState } from 'react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'

function App() {
  const [sites, setSites] = useState([])
  const [statistics, setStatistics] = useState({})
  const [globalStatistics, setGlobalStatistics] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [showForm, setShowForm] = useState(false)
  const [siteName, setSiteName] = useState('')
  const [siteUrl, setSiteUrl] = useState('')

  const [history, setHistory] = useState([])
  const [historySite, setHistorySite] = useState(null)
  const [historyLoading, setHistoryLoading] = useState(false)

  // Загрузка сайтов, статистики и общей статистики
  async function loadSites() {
    try {
      const response = await fetch(`${API_URL}/sites`)

      if (!response.ok) {
        throw new Error('Не удалось получить список сайтов')
      }

      const data = await response.json()
      setSites(data)

      const stats = {}

      await Promise.all(
        data.map(async (site) => {
          try {
            const result = await fetch(
              `${API_URL}/sites/${site.id}/statistics`
            )

            if (result.ok) {
              stats[site.id] = await result.json()
            }
          } catch {
            console.error(
              `Ошибка загрузки статистики сайта ${site.id}`
            )
          }
        })
      )

      setStatistics(stats)

      const globalResponse = await fetch(
        `${API_URL}/statistics`
      )

      if (!globalResponse.ok) {
        throw new Error('Не удалось получить общую статистику')
      }

      const globalData = await globalResponse.json()
      setGlobalStatistics(globalData)

      setError('')
    } catch (err) {
      setError('Не удалось загрузить данные Backend')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  // Автоматическое обновление
  useEffect(() => {
    loadSites()

    const interval = setInterval(loadSites, 15000)

    return () => clearInterval(interval)
  }, [])

  // Добавление сайта
  async function addSite(event) {
    event.preventDefault()

    try {
      const response = await fetch(`${API_URL}/sites`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          name: siteName,
          url: siteUrl
        })
      })

      if (!response.ok) {
        const data = await response.json()
        throw new Error(data.detail || 'Ошибка добавления сайта')
      }

      setSiteName('')
      setSiteUrl('')
      setShowForm(false)

      await loadSites()
    } catch (err) {
      alert(err.message)
    }
  }

  // Удаление сайта
  async function deleteSite(id) {
    if (!window.confirm(
      'Удалить этот сайт и его историю проверок?'
    )) {
      return
    }

    try {
      const response = await fetch(
        `${API_URL}/sites/${id}`,
        { method: 'DELETE' }
      )

      if (!response.ok) {
        throw new Error('Не удалось удалить сайт')
      }

      await loadSites()
    } catch (err) {
      alert(err.message)
    }
  }

  // Ручная проверка
  async function checkSite(id) {
    try {
      const response = await fetch(
        `${API_URL}/sites/${id}/check`,
        { method: 'POST' }
      )

      if (!response.ok) {
        throw new Error('Ошибка проверки сайта')
      }

      await loadSites()
    } catch (err) {
      alert(err.message)
    }
  }

  // Загрузка истории
  async function openHistory(site) {
    setHistorySite(site)
    setHistoryLoading(true)
    setHistory([])

    try {
      const response = await fetch(
        `${API_URL}/sites/${site.id}/history`
      )

      if (!response.ok) {
        throw new Error('Не удалось загрузить историю')
      }

      const data = await response.json()
      setHistory(data)
    } catch (err) {
      alert(err.message)
    } finally {
      setHistoryLoading(false)
    }
  }

  // Закрытие истории
  function closeHistory() {
    setHistorySite(null)
    setHistory([])
  }

  // Общая статистика
  const totalSites = sites.length

  const onlineSites = sites.filter(
    site => statistics[site.id]?.last_status === true
  ).length

  const offlineSites = sites.filter(
    site => statistics[site.id]?.last_status === false
  ).length

  const unknownSites = totalSites - onlineSites - offlineSites

  const averageResponse =
    globalStatistics?.average_response_time != null
      ? Math.round(globalStatistics.average_response_time)
      : null

  return (
    <div className="app">

      <header className="header">
        <h1>WebMonitor</h1>

        <span className="header-status">
          Backend подключён
        </span>
      </header>

      <main className="main">

        <section className="welcome">
          <h2>Мониторинг веб-приложений</h2>

          <p>
            Контролируйте доступность сайтов,
            время отклика и историю проверок.
          </p>
        </section>

        {/* Общая статистика */}
        <section className="stats">

          <div className="stat-card">
            <span>Всего сайтов</span>
            <strong>{totalSites}</strong>
          </div>

          <div className="stat-card">
            <span>Доступны</span>
            <strong>{onlineSites}</strong>
          </div>

          <div className="stat-card">
            <span>Недоступны</span>
            <strong>{offlineSites}</strong>
          </div>

          <div className="stat-card">
            <span>Средний отклик</span>
            <strong>
              {averageResponse !== null
                ? `${averageResponse} мс`
                : '—'}
            </strong>
          </div>

          <div className="stat-card">
            <span>Без данных</span>
            <strong>{unknownSites}</strong>
          </div>

        </section>

        {/* Список сайтов */}
        <section className="sites-section">

          <div className="section-heading">
            <h2>Отслеживаемые сайты</h2>

            <button
              onClick={() => setShowForm(!showForm)}
            >
              + Добавить сайт
            </button>
          </div>

          {/* Форма добавления */}
          {showForm && (
            <form
              className="site-form"
              onSubmit={addSite}
            >

              <input
                type="text"
                placeholder="Название сайта"
                value={siteName}
                onChange={event =>
                  setSiteName(event.target.value)
                }
                required
              />

              <input
                type="url"
                placeholder="https://example.com"
                value={siteUrl}
                onChange={event =>
                  setSiteUrl(event.target.value)
                }
                required
              />

              <button type="submit">
                Сохранить
              </button>

            </form>
          )}

          {error && (
            <p className="error-message">{error}</p>
          )}

          {loading ? (
            <div className="empty-state">
              <p>Загрузка данных...</p>
            </div>
          ) : sites.length === 0 ? (
            <div className="empty-state">
              <h3>Сайты пока не добавлены</h3>
              <p>
                Добавьте первый сайт, чтобы начать мониторинг.
              </p>
            </div>
          ) : (

            <div className="sites-list">

              {sites.map(site => {
                const stat = statistics[site.id]

                const isOnline = stat?.last_status === true
                const isOffline = stat?.last_status === false

                return (
                  <div
                    className="site-row"
                    key={site.id}
                  >

                    <div className="site-info">
                      <strong>{site.name}</strong>
                      <span>{site.url}</span>
                    </div>

                    <div className="site-status">
                      <span className={
                        isOnline
                          ? 'status-online'
                          : 'status-offline'
                      }>
                        {isOnline
                          ? 'Online'
                          : isOffline
                            ? 'Offline'
                            : 'Нет данных'}
                      </span>
                    </div>

                    <div className="site-response">
                      {stat?.average_response_time != null
                        ? `${Math.round(
                            stat.average_response_time
                          )} мс`
                        : '—'}
                    </div>

                    <div className="site-actions">

                      <button
                        onClick={() => checkSite(site.id)}
                      >
                        Проверить
                      </button>

                      <button
                        onClick={() => openHistory(site)}
                      >
                        История
                      </button>

                      <button
                        className="delete-button"
                        onClick={() => deleteSite(site.id)}
                      >
                        Удалить
                      </button>

                    </div>

                  </div>
                )
              })}

            </div>
          )}

        </section>

      </main>

      {/* Окно истории проверок */}
      {historySite && (
        <div
          className="modal-overlay"
          onClick={closeHistory}
        >

          <div
            className="history-modal"
            onClick={event => event.stopPropagation()}
          >

            <div className="modal-header">

              <div>
                <h2>История проверок</h2>
                <p>{historySite.name}</p>
              </div>

              <button
                className="close-button"
                onClick={closeHistory}
              >
                ✕
              </button>

            </div>

            {historyLoading ? (
              <p className="history-message">
                Загрузка истории...
              </p>
            ) : history.length === 0 ? (
              <p className="history-message">
                История проверок пока пуста.
              </p>
            ) : (

              <div className="history-list">

                {history.map(item => (
                  <div
                    className="history-item"
                    key={item.id}
                  >

                    <div className="history-result">

                      <span className={
                        item.is_available
                          ? 'status-online'
                          : 'status-offline'
                      }>
                        {item.is_available
                          ? 'Online'
                          : 'Offline'}
                      </span>

                      <span className="history-date">
                        {new Date(
                          item.checked_at
                        ).toLocaleString('ru-RU')}
                      </span>

                    </div>

                    <div className="history-details">

                      <span>
                        HTTP: {item.status_code ?? '—'}
                      </span>

                      <span>
                        Отклик: {
                          item.response_time != null
                            ? `${Math.round(
                                item.response_time
                              )} мс`
                            : '—'
                        }
                      </span>

                    </div>

                    {item.error_message && (
                      <p className="history-error">
                        {item.error_message}
                      </p>
                    )}

                  </div>
                ))}

              </div>
            )}

          </div>

        </div>
      )}

    </div>
  )
}

export default App