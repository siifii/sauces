import { createRawSnippet } from 'svelte'
import { fireEvent, render, screen } from '@testing-library/svelte'
import { describe, expect, it, vi } from 'vitest'
import Button from './Button.svelte'

const label = createRawSnippet(() => ({ render: () => '<span>Save</span>' }))

describe('Button', () => {
  it('renders its children and calls onclick', async () => {
    const onclick = vi.fn()
    render(Button, { props: { children: label, onclick } })
    await fireEvent.click(screen.getByRole('button', { name: 'Save' }))
    expect(onclick).toHaveBeenCalledTimes(1)
  })

  it('renders disabled', () => {
    render(Button, { props: { children: label, disabled: true } })
    expect((screen.getByRole('button', { name: 'Save' }) as HTMLButtonElement).disabled).toBe(true)
  })
})
